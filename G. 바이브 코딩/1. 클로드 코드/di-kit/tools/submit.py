"""오늘 만든 것을 확인하고 GitHub 저장소로 제출한다.

  python ../di-kit/tools/submit.py D1          # 만든 것 확인 + 아직 올리지 않은 것 알려 주기
  python ../di-kit/tools/submit.py D1 --push   # 확인한 뒤 커밋하고 GitHub에 올린다 (제출)

교시가 끝날 때마다 실행해도 된다. 파일이 있는지만 본다. 내용이 좋은지는 보지 않는다.
제출은 내 GitHub 저장소에 올리는(push) 것이다. di-kit/docs/submit_with_github.md 참고.
"""
import re
import subprocess
import sys

from _common import INFO, KIT, NG, OK, ROOT

VENDOR = KIT / "vendor" / "data-plugin-1.1.0" / "skills"
EXAMPLES = KIT / "examples" / "skills"


def nonempty(rel):
    p = ROOT / rel
    return p.exists() and p.read_text(encoding="utf-8", errors="ignore").strip() != ""


def note_answers(section):
    """notes/D1.md 에서 '## <section>' 아래 '답:' 칸 가운데 채운 수 / 전체 수"""
    p = ROOT / "notes" / "D1.md"
    if not p.exists():
        return 0, 0
    text = p.read_text(encoding="utf-8")
    m = re.search(rf"^## {re.escape(section)}.*?(?=^## |\Z)", text, flags=re.M | re.S)
    if not m:
        return 0, 0
    ans = re.findall(r"^[ \t]*답[ \t]*:[ \t]*(.*)$", m.group(0), flags=re.M)
    return sum(1 for a in ans if a.strip()), len(ans)


def my_skills():
    d = ROOT / ".claude" / "skills"
    if not d.exists():
        return []
    vendor = {x.name for x in VENDOR.iterdir()} if VENDOR.exists() else set()
    out = []
    for s in sorted(d.iterdir()):
        f = s / "SKILL.md"
        if not f.exists() or s.name in vendor:
            continue
        ex = EXAMPLES / s.name / "SKILL.md"
        if ex.exists() and ex.read_text(encoding="utf-8") == f.read_text(encoding="utf-8"):
            continue  # 예시를 그대로 복사한 것은 세지 않는다
        out.append(s)
    return out


def d1():
    rows = []

    def add(period, label, ok, where):
        rows.append((period, label, ok, where))

    a, n = note_answers("2교시")
    add(2, "CLAUDE.md", nonempty("CLAUDE.md"), "CLAUDE.md")
    add(2, f"기록지 2교시 ({a}/{n})", n > 0 and a == n, "notes/D1.md")
    skills = my_skills()
    a, n = note_answers("3교시")
    add(3, "나만의 스킬" + (f": {', '.join(s.name for s in skills)}" if skills else ""), bool(skills),
        ".claude/skills/<이름>/SKILL.md")
    add(3, f"기록지 3교시 ({a}/{n})", n > 0 and a == n, "notes/D1.md")
    codes = [p for p in (ROOT / "analysis").glob("*.py")] if (ROOT / "analysis").exists() else []
    add(4, f"분석 코드 ({len(codes)}개)", bool(codes), "analysis/*.py")
    add(4, "질문의 답", nonempty("outputs/answer.md"), "outputs/answer.md")
    add(5, "대시보드", nonempty("outputs/dashboard.html"), "outputs/dashboard.html")
    add(5, "메모", nonempty("outputs/memo.md"), "outputs/memo.md")
    a, n = note_answers("6교시")
    add(6, f"기록지 6교시 ({a}/{n})", n > 0 and a == n, "notes/D1.md")
    add(7, "다음 달에 따라오지 않은 것", nonempty("outputs/next_month.md"), "outputs/next_month.md")
    return rows, skills


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def git_state():
    """(저장소인가, 원격이 있나, 커밋 안 된 파일 수, 올리지 않은 커밋 수)"""
    code, _ = git("rev-parse", "--is-inside-work-tree")
    if code != 0:
        return False, False, 0, 0
    code, _ = git("remote", "get-url", "origin")
    has_remote = code == 0
    _, st = git("status", "--porcelain")
    dirty = len([x for x in st.splitlines() if x.strip()])
    code, ahead = git("rev-list", "--count", "@{u}..HEAD")
    unpushed = int(ahead) if code == 0 and ahead.isdigit() else -1  # -1: 아직 한 번도 올리지 않음
    return True, has_remote, dirty, unpushed


def main():
    if len(sys.argv) < 2 or sys.argv[1] != "D1":
        print("사용법: python ../di-kit/tools/submit.py D1 [--push]")
        sys.exit(1)

    rows, _ = d1()
    print("D1 제출물 확인 (기본 과제)\n")
    for period, label, ok, where in rows:
        print(f"{OK if ok else NG} {period}교시  {label:<34} {where}")
    print(f"\n{sum(1 for r in rows if r[2])}/{len(rows)}")

    is_repo, has_remote, dirty, unpushed = git_state()
    print("\nGitHub 제출 상태")
    if not is_repo or not has_remote:
        print(f"{NG} 이 폴더가 내 GitHub 저장소와 연결되어 있지 않습니다. di-kit/docs/submit_with_github.md의 '처음 한 번'을 보세요.")
        return

    if "--push" in sys.argv:
        if dirty:
            git("add", "-A")
            code, out = git("commit", "-m", "D1 제출")
            if code != 0:
                print(f"{NG} 커밋 실패\n{out}")
                return
        code, out = git("push", "-u", "origin", "HEAD")
        if code != 0:
            print(f"{NG} 올리기(push) 실패. 아래 메시지를 Claude에게 보여 주고 물어보세요.\n{out}")
            return
        _, url = git("remote", "get-url", "origin")
        _, sha = git("rev-parse", "--short", "HEAD")
        print(f"{OK} 제출했습니다. 저장소: {url}  (커밋 {sha})")
        return

    print(f"{OK if dirty == 0 else NG} 커밋하지 않은 파일: {dirty}개")
    if unpushed == -1:
        print(f"{NG} 아직 GitHub에 한 번도 올리지 않았습니다.")
    else:
        print(f"{OK if unpushed == 0 else NG} GitHub에 올리지 않은 커밋: {unpushed}개")
    if dirty or unpushed:
        print(f"\n{INFO} 제출하려면: python ../di-kit/tools/submit.py D1 --push")
        print("   또는 Claude에게 \"커밋하고 GitHub에 올려 줘\"라고 시킵니다.")
    else:
        print(f"\n{OK} 지금까지 만든 것이 모두 GitHub에 올라가 있습니다.")


if __name__ == "__main__":
    main()
