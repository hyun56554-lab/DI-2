"""다음 달 데이터 넣어 보기 (7교시).

내 저장소 폴더 안에서 실행한다. 한 달 뒤 데이터는 수업 키트(di-kit/data/next_month)에 있다.
  python ../di-kit/tools/next_month.py            # 한 달 뒤 데이터로 바꾼다 (원래 데이터는 보관)
  python ../di-kit/tools/next_month.py --restore  # 원래 데이터로 되돌린다
"""
import shutil
import sys

from _common import KIT, NG, OK, ROOT

DATA = ROOT / "input" / "data"
BACKUP = ROOT / "input" / "data_before"
NEXT = KIT / "data" / "next_month"

if "--restore" in sys.argv:
    if not BACKUP.exists():
        print("되돌릴 보관본이 없습니다.")
        sys.exit(0)
    for f in BACKUP.glob("*.csv"):
        shutil.copy(f, DATA / f.name)
    shutil.rmtree(BACKUP)
    print(f"{OK} 원래 데이터(2026-10-31까지)로 되돌렸습니다.")
    sys.exit(0)

if not NEXT.exists():
    print(f"{NG} {NEXT} 가 없습니다. 수업 키트를 최신본으로 받았는지 확인하세요.")
    sys.exit(1)
if not BACKUP.exists():
    BACKUP.mkdir(parents=True)
    for f in DATA.glob("*.csv"):
        shutil.copy(f, BACKUP / f.name)
for f in NEXT.glob("*.csv"):
    shutil.copy(f, DATA / f.name)

print(f"{OK} input/data가 한 달 뒤 데이터(2026-11-30까지)로 바뀌었습니다.")
print("""
한 달이 지났습니다. 마케팅팀장이 같은 질문을 다시 합니다.

  "지난번에 9월 고객이 재구매를 덜 한다고 했죠. 10월에 처음 구매한 고객은 어떤가요?
   9월 고객과 비교해 주세요. 대시보드도 새 숫자로 보고 싶습니다."

4~5교시에 만든 분석 코드와 대시보드로 이 질문에 답해 보세요.
다시 해야 했던 일과 따라오지 않은 것을 outputs/next_month.md에 적습니다.
""")
