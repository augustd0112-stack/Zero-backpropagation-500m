"""Bundle only the chat deliverables and verify every archived member."""
from pathlib import Path
import json
import hashlib
import zipfile
from voice_freeze import verify, digest

PREFIX = "NeuralLego-Chat/"
DEST = Path("dist/NeuralLego-Chat.zip")
def package():
    verify()
    names = set("""
    CHAT.md FIRST_CHAT.md ARCHITECTURE.md Run-Chat.cmd listener_package.cmd
    listener.py chat_package.cmd conversation.py compare_chat.py rate_chat.py
    verify_attention.py gpu_verify.py turn_kernel.c kernel.c turn_native.cmd
    turn.dll native.cmd neural.dll NeuralLegoListener.spec NeuralLegoChat.spec
    dist/NeuralLegoListener.exe models/listener-500m.npz models/listener-small.npz
    models/chat-500m.npz models/chat-small.npz models/core.npz
    engine.py circuits.py build.py arithmetic.py language.py order.py graph.py
    knowledge.py freeze.py evaluate.py holdout.py challenge.py baselines.py
    requirements.txt verification-requirements.txt verify_kernel.py package_chat.py
    results/freeze.json results/random.json results/rules.json results/core.json
    results/challenge-random.json results/challenge-rules.json supplemental.py
    """.split())
    for pattern in ("chat*.py","voice*.py","dialogue_v2/*.py","chat_results/*.json","voice_results/*.json"):
        names.update(p.as_posix() for p in Path(".").glob(pattern))
    checks = {p:digest(p) for p in sorted(names)}
    with zipfile.ZipFile(DEST,"w",zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for p in checks:
            z.write(p,PREFIX+p,compress_type=zipfile.ZIP_STORED if p.endswith(".exe") else zipfile.ZIP_DEFLATED)
        z.writestr(PREFIX+"SHA256.json",json.dumps(checks,indent=2)+"\n")
    with zipfile.ZipFile(DEST) as z:
        assert json.loads(z.read(PREFIX+"SHA256.json"))==checks
        assert len(z.infolist())==len(checks)+1
        for p,h in checks.items():
            with z.open(PREFIX+p) as f:
                assert hashlib.file_digest(f,"sha256").hexdigest()==h,p
    result={"archive":DEST.name,"bytes":DEST.stat().st_size,"files_verified":len(checks),
            "sha256":digest(DEST),"app_sha256":checks["dist/NeuralLegoListener.exe"]}
    DEST.with_name("chat-release.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)

if __name__=="__main__":
    package()
