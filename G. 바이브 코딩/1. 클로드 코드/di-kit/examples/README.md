# 예시 스킬

3교시에 읽어 보는 예시다. 스킬이 어느 정도 길이와 내용이면 되는지 감을 잡는 용도다.

| 스킬 | 하는 일 | 성격 |
|---|---|---|
| `til` | 오늘 대화에서 배운 것을 정리해 파일로 저장 | 정리해서 파일로 남기기 |
| `csv-glance` | CSV 파일을 정해진 형식으로 요약 | 코드를 실행하고 정해진 형식으로 답하기 |
| `explain-code` | 분석 코드를 단계별로 설명 | 읽고 설명하기 (아무것도 고치지 않음) |

써 보려면 폴더를 `.claude/skills/`로 복사한다.

```bash
cp -R ../di-kit/examples/skills/csv-glance .claude/skills/
```

그다음 Claude Code에서 `/csv-glance input/data/orders.csv`처럼 부른다.
