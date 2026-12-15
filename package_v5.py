"""Build and verify the portable V5 release from the project root."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

from v5_freeze import digest, inputs, verify

NAME = 'Zero-backpropagation-500m V5'
STEM = NAME.replace(' ', '-')
DEST = Path('dist') / (STEM + '.zip')
PREFIX = STEM + '/'
APP = 'dist/' + STEM + '.exe'
WEIGHTS = 'models/v5-500m.npz'
BASELINE = 'models/v4-500m.npz'
V4_REPORTS = ('bbh', 'svamp', 'gsm', 'stress', 'legacy', 'reasoning', 'regression')


def inventory():
    frozen = verify()['sha256']
    paths = set(inputs())
    if paths != set(frozen):
        raise RuntimeError('Unexpected V5 freeze inventory')
    if not {WEIGHTS, BASELINE, 'v4_blind.py', 'v5_easy.py'} <= paths:
        raise RuntimeError('Missing V5 model or comparison inputs in freeze manifest')
    paths.update((STEM + '.spec', APP))
    paths.update("""V5.md V5_RESULTS.md package_v5.py v5_package.cmd
        Run-V5.cmd Run-V5-Window.cmd v5.py v5_report.py v5_rates.py v5_freeze.py
        v5_client.py v5_window.py dialogue_v5/GRAPH.md dialogue_v5/semantic_math.md v5_results/freeze.json
        v3_dev.py voice_dev.py chat_dev.py v3_freeze.py chat_freeze.py freeze.py
        baselines.py neural.dll turn.dll native.cmd turn_native.cmd
        requirements.txt verification-requirements.txt
        verify_attention.py gpu_verify.py verify_kernel.py""".split())
    paths.update(f'v4_results/v4-500m-{suite}.json' for suite in V4_REPORTS)
    # dev_math --v4 can compile a quantity model or load the V4 small model.
    paths.update(('v4_engine.py', 'models/v4-small.npz', 'dialogue_v4/dev_quantities.py'))
    paths.update(p.as_posix() for p in Path('dialogue_v4').glob('*.py')
                 if not p.name.startswith('dev_'))
    for pattern in ('v5*.py', 'v5*.cmd', 'Run-V5*.cmd', 'dialogue_v5/*.py', 'v5_results/*.json'):
        paths.update(p.as_posix() for p in Path('.').glob(pattern) if p.is_file())
    root = Path.cwd()
    checks = {}
    for name in sorted(paths):
        src = Path(name)
        if not src.resolve(strict=True).is_relative_to(root) or src.is_symlink():
            raise RuntimeError('Unexpected release path: ' + name)
        checks[name] = frozen[name] if name in frozen else digest(src)
    return checks


def smoke(root):
    # Isolated interpreter, extracted project and installed dependencies only.
    offline = """import sys
def deny_network(event, args):
    if event in ('socket.connect', 'socket.getaddrinfo', 'socket.sendto'):
        raise RuntimeError('Unexpected network access: ' + event)
sys.addaudithook(deny_network)
sys.path.insert(0,'.')
"""
    launcher = offline + """import runpy
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')"""

    def run(args, lines=''):
        cp = subprocess.run(args, cwd=root, input=lines, capture_output=True,
                            text=True, encoding='utf-8', timeout=180)
        if cp.returncode:
            raise RuntimeError(f'{args[-1]} failed ({cp.returncode})\n{cp.stdout}\n{cp.stderr}')
        return cp.stdout

    py = [sys.executable, '-I', '-B', '-X', 'utf8', '-c', launcher]
    run([*py[:-1], offline + """
import v5_baselines, v5_controls, v5_check, v5_retention, v5_trace_audit, v5_context
import v5_client, v5_window, v4_engine
from v5_eval import prepare
import v3_bbh, v3_gsm
counts = dict(chat=30, reasoning=180, stress=160, regression=120,
              legacy=334, easy=200, previous=180)
for suite, expected in counts.items():
    actual = len(prepare(suite))
    if actual != expected:
        raise RuntimeError(f'{suite}: got {actual}, expected {expected}')
"""])
    run([*py[:-1], offline + """
sys.path.insert(0, 'dialogue_v4')
import dev_quantities
"""])
    for script in ('v5_freeze.py', 'v5_rates.py', 'v5_report.py'):
        run([*py, script])

    lines = ('Hi, my name is Wrenley.\nwhat is my name?\n(8 + 2) * 7\n:why\n'
             ':new\n:why\nwhat is my name?\n:new\nWhat is your name?\n:quit\n')

    def chat(command, *options):
        if run([*command, '--version']).strip() != NAME:
            raise RuntimeError(f'Expected {NAME} from {command[-1]}')
        return [json.loads(row) for row in run([*command, *options, '--json'], lines).splitlines()]

    replies = chat([*py, 'v5.py'], '--model', WEIGHTS)
    _, recall, math, replay, cleared, reset, identity = replies
    steps = math['reasoning_content']
    if (math['content'] != '70' or steps.splitlines()[:2] != ['8 + 2 = 10', '10 * 7 = 70']
            or replay != dict(content='', reasoning_content=steps)
            or cleared != dict(content='', reasoning_content='')
            or 'Wrenley' not in recall['content'] or not reset['content']
            or 'wrenley' in reset['content'].lower() or NAME not in identity['content']):
        raise RuntimeError(f'Failed V5 chat checks: {replies!r}')
    if chat([str(root / APP)]) != replies:
        raise RuntimeError('Extracted executable and Python chat responses differ')
    return replies


def build(archive, checks):
    manifest = (json.dumps(checks, indent=2) + '\n').encode('utf-8')
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for name in checks:
            z.write(name, PREFIX + name, compress_type=zipfile.ZIP_STORED if name == APP else None)
        z.writestr(PREFIX + 'SHA256.json', manifest)
    with tempfile.TemporaryDirectory(prefix='lego-v5-check-') as tmp:
        with zipfile.ZipFile(archive) as z:
            if z.namelist() != [PREFIX + p for p in (*checks, 'SHA256.json')]:
                raise RuntimeError('Unexpected archive entries')
            z.extractall(tmp)
        root = Path(tmp) / STEM
        if (root / 'SHA256.json').read_bytes() != manifest:
            raise RuntimeError('Extracted checksum manifest differs')
        for name, expected in checks.items():
            if digest(root / name) != expected:
                raise RuntimeError('Extracted file hash mismatch: ' + name)
        return smoke(root)


def main():
    checks = inventory()
    # Keep the last verified release intact if any build or smoke check fails.
    with tempfile.TemporaryDirectory(prefix='lego-v5-build-', dir=DEST.parent) as tmp:
        archive = Path(tmp) / DEST.name
        replies = build(archive, checks)
        result = dict(model=NAME, archive=DEST.name, bytes=archive.stat().st_size,
                      files_verified=len(checks), sha256=digest(archive),
                      app_sha256=checks[APP], weights_sha256=checks[WEIGHTS],
                      baseline_sha256=checks[BASELINE], smoke=replies)
        report = Path(tmp) / 'v5-release.json'
        report.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        archive.replace(DEST)
        report.replace(DEST.with_name(report.name))
    print(result)


if __name__ == '__main__':
    main()
