"""[대비용] Data 플러그인 스킬(1.1.0 고정본)을 내 저장소의 .claude/skills/로 복사한다.

Data 플러그인은 공식 방법으로 설치한다(di-kit/docs/claude_code_basics.md의 '플러그인').
이 도구는 그 설치가 막혔을 때만 쓴다.

  python ../di-kit/tools/install_data_skills.py   (내 저장소 폴더 안에서)

복사한 뒤에는 앞의 data: 없이 /explore-data, /analyze 처럼 부른다.
"""
import shutil

from _common import KIT, OK, ROOT

SRC = KIT / "vendor" / "data-plugin-1.1.0" / "skills"
DST = ROOT / ".claude" / "skills"

DST.mkdir(parents=True, exist_ok=True)
for d in sorted(SRC.iterdir()):
    if d.is_dir():
        shutil.copytree(d, DST / d.name, dirs_exist_ok=True)
        print(f"{OK} {d.name}")
print("\n복사했습니다(대비용). Claude Code에서 / 를 입력해 explore-data, analyze 등이 보이는지 확인하세요.")
print("이 방법으로 설치했다면 교안의 /data:analyze 를 /analyze 처럼 앞의 data: 없이 부릅니다.")
print("보이지 않으면 /reload-skills 를 입력하거나 Claude Code를 다시 실행합니다.")
