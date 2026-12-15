"""Build and verify the portable V4 release from the project root."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

from v4_freeze import digest, inputs, verify

NAME = 'Zero-backpropagation-500m V4'
STEM = NAME.replace(' ', '-')
DEST = Path('dist') / (STEM + '.zip')
PREFIX = STEM + '/'
APP = 'dist/' + STEM + '.exe'
WEIGHTS = 'models/v4-500m.npz'


def inventory():
    frozen = verify()['sha256']
    paths = set(inputs())
    if paths != set(frozen):
        raise RuntimeError('Unexpected V4 freeze inventory')
    paths.update((STEM + '.spec', APP))
    paths.update("""V4.md V4_RESULTS.md package_v4.py v4_package.cmd
        Run-V4.cmd Run-V4-Window.cmd v4.py v4_report.py v4_rates.py v4_freeze.py
        dialogue_v4/GRAPH.md v4_results/freeze.json
        v3_dev.py voice_dev.py chat_dev.py v3_freeze.py chat_freeze.py freeze.py
        baselines.py neural.dll turn.dll native.cmd turn_native.cmd
        requirements.txt verification-requirements.txt
        verify_attention.py gpu_verify.py verify_kernel.py
        v3_results/v3-500m-gsm.json v3_results/v3-500m-bbh.json
        v3_results/regression.json v3_results/reasoning.json""".split())
    for pattern in ('v4*.py', 'v4*.cmd', 'Run-V4*.cmd', 'dialogue_v4/*.py', 'v4_results/*.json'):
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
    launcher = """import runpy,sys
sys.path.insert(0,'.')
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')"""

    def run(args, lines=''):
        cp = subprocess.run(args, cwd=root, input=lines, capture_output=True,
                            text=True, encoding='utf-8', timeout=180)
        if cp.returncode:
            raise RuntimeError(f'{args[-1]} failed ({cp.returncode})\n{cp.stdout}\n{cp.stderr}')
        return cp.stdout

    py = [sys.executable, '-I', '-B', '-X', 'utf8', '-c', launcher]
    run([*py[:-1], """import sys
sys.path.insert(0, '.')
import v4_baselines, v4_controls, v4_check, v4_retention, v4_trace_audit, v4_context
from v4_eval import prepare
import v3_bbh, v3_gsm
for suite,n in zip(('chat','reasoning','stress','regression','legacy'),(30,180,160,120,334)):
    assert len(prepare(suite)) == n, suite
"""])
    for script in ('v4_freeze.py', 'v4_rates.py', 'v4_report.py'):
        run([*py, script])

    lines = ('Hi, my name is Wrenley.\nwhat is my name?\n(8 + 2) * 7\n:why\n'
             ':new\n:why\nwhat is my name?\n:new\nWhat is your name?\n:quit\n')

    def chat(command):
        return [json.loads(row) for row in run([*command, '--json'], lines).splitlines()]

    replies = chat([*py, 'v4.py', '--model', WEIGHTS])
    _, recall, math, replay, cleared, reset, identity = replies
    steps = math['reasoning_content']
    if (math['content'] != '70' or steps.splitlines()[:2] != ['8 + 2 = 10', '10 * 7 = 70']
            or replay != dict(content='', reasoning_content=steps)
            or cleared != dict(content='', reasoning_content='')
            or 'Wrenley' not in recall['content'] or not reset['content']
            or 'wrenley' in reset['content'].lower() or NAME not in identity['content']):
        raise RuntimeError(f'Failed V4 chat checks: {replies!r}')
    if chat([str(root / APP)]) != replies:
        raise RuntimeError('Extracted executable and Python chat responses differ')
    return replies


def build(archive, checks):
    manifest = (json.dumps(checks, indent=2) + '\n').encode('utf-8')
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for name in checks:
            z.write(name, PREFIX + name, compress_type=zipfile.ZIP_STORED if name == APP else None)
        z.writestr(PREFIX + 'SHA256.json', manifest)
    with tempfile.TemporaryDirectory(prefix='lego-v4-check-') as tmp:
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
    with tempfile.TemporaryDirectory(prefix='lego-v4-build-', dir=DEST.parent) as tmp:
        archive = Path(tmp) / DEST.name
        replies = build(archive, checks)
        result = dict(model=NAME, archive=DEST.name, bytes=archive.stat().st_size,
                      files_verified=len(checks), sha256=digest(archive),
                      app_sha256=checks[APP], weights_sha256=checks[WEIGHTS], smoke=replies)
        report = Path(tmp) / 'v4-release.json'
        report.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        archive.replace(DEST)
        report.replace(DEST.with_name(report.name))
    print(result)


if __name__ == '__main__':
    main()
