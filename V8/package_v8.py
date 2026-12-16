"""Build and smoke-test the portable V8 Windows archive from the project root.

Run after the V8 model freeze, evaluation, report and executable build.
The only network-dependent operation in the distribution is the optional
download of missing public tests when an evaluator is explicitly run.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

from freeze import digest


NAME = 'Zero-backpropagation-500m V8'
STEM = NAME.replace(' ', '-')
DEST = Path('dist') / (STEM + '.zip')
PREFIX = STEM + '/'
APP = 'dist/' + STEM + '.exe'
WEIGHTS = 'models/v8-500m.npz'
SMALL = 'models/v8-small.npz'
BASELINE = 'models/v7-500m.npz'
LOCK = 'v8_results/freeze.json'
V5_REPORTS = ('gsm', 'svamp', 'bbh', 'previous', 'stress', 'legacy',
              'regression', 'easy', 'reasoning', 'chat')
NOTICES = Path('public/Zero-backpropagation-500m/third_party')


def sources():
    """Map archive names to local files. Exclude caches and external datasets."""
    paths = set("""V8.md V8_RESULTS.md package_v8.py v8_package.cmd
        Run-V8.cmd Run-V8-Window.cmd Run-V8-R9700.cmd build/ggraph.c build/ggraph.cmd build/ggraph.dll v8.py v8_report.py v8_freeze.py
        v8_client.py v8_window.py v8_eval.py v8_unseen.py
        dialogue_v8/compile_v8.py dialogue_v8/chat_compile.py
        v5_engine.py v5_eval.py v5_blind.py v5_easy.py v5_results/bbh_checksums.json
        v5_check.py v5_properties.py v5_freeze.py v7_results/freeze.json
        v4_blind.py v4_engine.py v3_blind.py v3_stress.py v3_bbh.py v3_gsm.py v3_freeze.py
        v3_dev.py voice_dev.py chat_dev.py holdout.py challenge.py baselines.py
        circuits.py arithmetic.py language.py order.py graph.py knowledge.py
        build.py engine.py chat_engine.py chat_tech.py chat_tech_more.py
        chat_world.py chat_world_more.py chat_freeze.py voice_freeze.py freeze.py
        kernel.c turn_kernel.c neural.dll turn.dll native.cmd turn_native.cmd
        requirements.txt verification-requirements.txt
        verify_attention.py gpu_verify.py verify_kernel.py""".split())
    paths.update((APP, WEIGHTS, SMALL, BASELINE, LOCK))
    paths.update(f'v7_results/v7-500m-{suite}.json' for suite in V5_REPORTS)
    # PyInstaller's generated spec contains machine-specific absolute paths.
    # Use the portable v8_pack_gpu.py build script instead.
    for pattern in ('v8*.py', 'dialogue_v8/*.py', 'dialogue_v8/*.md',
                    'v8_results/*.json', 'v8_results/*.md'):
        paths.update(p.as_posix() for p in Path('.').glob(pattern) if p.is_file())
    files = {name: Path(name) for name in paths}
    # A second packaging run from the extracted ZIP uses the vendored notices.
    notices = NOTICES if NOTICES.is_dir() else Path('third_party')
    for src in notices.rglob('*'):
        if src.is_file() and src.name.lower() in {
            'license', 'license.md', 'license.txt', 'cpython-license.txt',
            'tk.license.terms', 'copying', 'copying.txt', 'dragon4_license.txt'
        }:
            files['third_party/' + src.relative_to(notices).as_posix()] = src
    required = {'third_party/CPython-LICENSE.txt', 'third_party/tk.license.terms',
                'third_party/numpy/LICENSE.txt', 'third_party/pyinstaller/COPYING.txt',
                'third_party/pyopencl/LICENSE', 'third_party/pytools/LICENSE',
                'third_party/typing_extensions/LICENSE', 'third_party/platformdirs/LICENSE',
                'third_party/siphash24/LICENSE'}
    if not required <= files.keys():
        raise RuntimeError('Missing component notices: ' + ', '.join(sorted(required - files.keys())))
    return dict(sorted(files.items()))


def inventory(files):
    root = Path.cwd().resolve()
    for name, src in files.items():
        if (not src.is_file() or src.is_symlink()
                or src.resolve(strict=True) != root / src
                or Path(name).is_absolute() or '..' in Path(name).parts):
            raise RuntimeError('Missing or unexpected release path: ' + name)
    frozen = json.loads(files[LOCK].read_bytes())['sha256']
    if not {WEIGHTS, SMALL, BASELINE} <= frozen.keys():
        raise RuntimeError('Expected full, compact and comparison weights in the V8 freeze')
    missing = frozen.keys() - files.keys()
    if missing:
        raise RuntimeError('Missing frozen dependencies: ' + ', '.join(sorted(missing)))
    checks = {name: digest(src) for name, src in files.items()}
    for name, expected in frozen.items():
        if checks[name] != expected:
            raise RuntimeError('Changed after V8 freeze: ' + name)
    return checks


def smoke(root):
    """Load the extracted distribution outside the working checkout."""
    offline = """import sys
def deny_network(event, args):
    if event in ('socket.connect', 'socket.getaddrinfo', 'socket.sendto'):
        raise RuntimeError('Unexpected network access: ' + event)
sys.addaudithook(deny_network)
sys.path.insert(0, '.')
"""
    launcher = offline + """import runpy
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')"""

    def run(args, lines=''):
        cp = subprocess.run(args, cwd=root, input=lines, capture_output=True,
                            text=True, encoding='utf-8', timeout=240)
        if cp.returncode:
            raise RuntimeError(f'{args[-1]} failed ({cp.returncode})\n{cp.stdout}\n{cp.stderr}')
        return cp.stdout

    py = [sys.executable, '-I', '-B', '-X', 'utf8', '-c', launcher]
    run([*py[:-1], offline + """
import v8_eval, v8_client, v8_window, v8_unseen, v8_radeon
import ast
from pathlib import Path
for script in Path('.').glob('v8*.py'):
    ast.parse(script.read_text(encoding='utf-8-sig'),filename=str(script))
import v8_rebuild, v8_context, v8_retention, v8_properties, v8_witness_check
import v8_development, v8_topics, v8_baselines, v8_coverage
import v8_paths, v8_transfer, v8_fresh, v8_examples
import v8_finaltest, v8_finalblind, v8_independent, v8_blind, v8_stability, v8_external, v8_sealed
assert len(list(v8_sealed.cases()))==160
assert len(list(v8_blind.cases()))==200
assert len(list(v8_finalblind.cases()))==120
assert len(list(v8_fresh.cases()))==200
import v5_check
import v3_bbh, v3_gsm
from v5_eval import prepare
for suite in v8_coverage.DATASETS:
    for version in ('v7', 'v8'):
        v8_coverage.archived(version, suite)
counts = dict(chat=30, reasoning=180, stress=160, regression=120,
              legacy=334, easy=200, previous=180)
for suite, expected in counts.items():
    actual = len(prepare(suite))
    if actual != expected:
        raise RuntimeError(f'{suite}: got {actual}, expected {expected}')
"""])
    run([*py, 'v8_freeze.py'])
    report = root / 'V8_RESULTS.md'
    reference = report.read_bytes()
    # Only the extracted copy is moved aside, ensuring the report was rebuilt.
    report.rename(root.parent / 'reference.md')
    run([*py, 'v8_report.py'])
    if not reference or report.read_bytes() != reference:
        raise RuntimeError('Recreated V8 report differs from the shipped report')

    lines = ('Hi, my name is Wrenley.\nwhat is my name?\n(8 + 2) * 7\n:why\n'
             'double that\n:new\n:why\nwhat is my name?\n:new\nWhat is your name?\n:quit\n')

    def chat(command, *options):
        if run([*command, '--version']).strip() != NAME:
            raise RuntimeError(f'Expected {NAME} from {command[-1]}')
        return [json.loads(row) for row in run([*command, *options, '--json'], lines).splitlines()]

    replies = chat([*py, 'v8.py'], '--model', WEIGHTS)
    _, recall, math, replay, follow, cleared, reset, identity = replies
    steps = math['reasoning_content']
    if (math['content'] != '70' or steps.splitlines()[:2] != ['8 + 2 = 10', '10 * 7 = 70']
            or replay != dict(content='', reasoning_content=steps) or follow['content'] != '140'
            or cleared != dict(content='', reasoning_content='')
            or 'Wrenley' not in recall['content'] or not reset['content']
            or 'wrenley' in reset['content'].lower() or NAME not in identity['content']):
        raise RuntimeError(f'Failed V8 chat checks: {replies!r}')
    if chat([str(root / APP)]) != replies:
        raise RuntimeError('Extracted executable and Python chat responses differ')
    return replies


def build(archive, files, checks):
    manifest = (json.dumps(checks, indent=2) + '\n').encode('utf-8')
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for name, src in files.items():
            z.write(src, PREFIX + name, compress_type=zipfile.ZIP_STORED if name == APP else None)
        z.writestr(PREFIX + 'SHA256.json', manifest)
    with tempfile.TemporaryDirectory(prefix='lego-v8-check-') as tmp:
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
    files = sources()
    checks = inventory(files)
    # Do not replace the previous release if packaging or validation fails.
    with tempfile.TemporaryDirectory(prefix='lego-v8-build-', dir=DEST.parent) as tmp:
        archive = Path(tmp) / DEST.name
        replies = build(archive, files, checks)
        result = dict(model=NAME, archive=DEST.name, bytes=archive.stat().st_size,
                      files_verified=len(checks), sha256=digest(archive),
                      app_sha256=checks[APP], weights_sha256=checks[WEIGHTS],
                      small_sha256=checks[SMALL], baseline_sha256=checks[BASELINE],
                      freeze_verified=True, report_reproduced=True,
                      python_and_exe_matched=True, smoke=replies)
        report = Path(tmp) / 'v8-release.json'
        report.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        archive.replace(DEST)
        report.replace(DEST.with_name(report.name))
    print(result)


if __name__ == '__main__':
    main()
