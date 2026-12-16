"""Test the packaged R9700 terminal and hidden window using the frozen logs."""
import hashlib, json, subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def main():
    app=ROOT/'dist/Zero-backpropagation-500m-V8.exe'
    out=ROOT/'v8_results'
    def run(*args,lines=''):
        test=subprocess.run([str(app),'--require-gpu',*args],cwd=ROOT,
            text=True,encoding='utf-8',input=lines,capture_output=True,timeout=180)
        if test.returncode or 'AMD Radeon AI PRO R9700' not in test.stderr:
            raise RuntimeError(test.stderr)
        return test
    oracle=json.loads((out/'dialogues.json').read_bytes())['v8-500m']
    lines,answers=[],[]
    for title,turns in oracle.items():
        lines.append(':new')
        for turn in turns:
            lines.append(turn['message'])
            answers.append(dict(content=turn['reply'],reasoning_content=turn['readout']))
    test=run('--terminal','--json',lines='\n'.join(lines+[':quit','']))
    assert [json.loads(s) for s in test.stdout.splitlines()]==answers
    window=out/'radeon_window.json'
    run('--test-client',str(window))
    assert json.loads(window.read_bytes())==json.loads((out/'app.json').read_bytes())
    result=dict(sha256=hashlib.sha256(app.read_bytes()).hexdigest(),backend=test.stderr.strip(),
                transcript_turns_matched=len(answers),sessions=len(oracle),window_matched=True)
    (out/'radeon_exe.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(result)

if __name__=='__main__':main()
