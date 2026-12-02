"""설치 점검 (개강 전 사전 과제).

  python ../di-kit/tools/setup_check.py   (내 저장소 폴더 안에서)
"""
import shutil
import subprocess
import sys

from _common import INFO, NG, OK, ROOT

ok_all = True


def check(label, ok, hint=""):
    global ok_all
    ok_all = ok_all and ok
    print(f"{OK if ok else NG} {label}" + (f"  — {hint}" if (hint and not ok) else ""))


check("Python 3.10 이상", sys.version_info >= (3, 10), f"지금 {sys.version.split()[0]}")
try:
    import pandas  # noqa: F401
    check("pandas 설치", True)
except ImportError:
    check("pandas 설치", False, "pip install pandas")
check("내 저장소 찾음", (ROOT / "input" / "context.md").exists(), f"{ROOT} 에 input/context.md가 없습니다. 내 저장소 폴더 안에서 실행하세요")
check("실습 데이터 있음", (ROOT / "input" / "data" / "orders.csv").exists())

git = shutil.which("git")
check("git 설치", bool(git), "https://git-scm.com 에서 설치")
if git:
    r = subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT, capture_output=True, text=True)
    check("이 폴더가 내 GitHub 저장소와 연결됨", r.returncode == 0 and "github.com" in r.stdout,
          "di-kit/docs/submit_with_github.md의 '처음 한 번'")

claude = shutil.which("claude")
ver = ""
if claude:
    try:
        ver = subprocess.run([claude, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:  # noqa: BLE001
        pass
if ver:
    print(f"{OK} Claude Code(터미널) 설치 {ver}")
else:
    print(f"{INFO} 터미널용 Claude Code가 보이지 않습니다. 데스크톱 앱으로 시작해도 됩니다. "
          "D5에는 터미널용이 필요합니다 (di-kit/docs/claude_code_basics.md).")

print("\n준비되었습니다." if ok_all else "\n✗ 항목을 해결한 뒤 다시 실행하세요.")
