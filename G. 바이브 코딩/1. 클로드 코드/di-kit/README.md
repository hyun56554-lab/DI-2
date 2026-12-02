# di-kit — 바이브하게 데이터 분석하기 수업 키트

수업에 필요하지만 **내 저장소(`di-pipeline`)에 넣지 않는 것**을 모은 폴더다. 내 저장소와 같은 작업 폴더에 둔다.
내 저장소에는 파이프라인만 남겨 프로젝트 모듈에 그대로 가져간다.

```
작업 폴더/
├── di-pipeline/   내 저장소 (GitHub에 올려 제출한다)
└── di-kit/        이 키트 (강사 저장소에서 받는다. 내 저장소에 넣지 않는다)
```

| 폴더 | 내용 |
|---|---|
| `tasks/` | 날마다의 과제 한 장 (`D1.md` ~) |
| `docs/` | Claude Code 기초, GitHub 제출 방법 |
| `examples/` | 3교시 예시 스킬 |
| `tools/` | 설치 확인, 다음 달 데이터, 제출, Data 스킬 대비용 설치 |
| `vendor/` | Anthropic Data 플러그인 1.1.0 고정본 (Apache-2.0). D2·D3에서 고쳐 쓸 원본 |
| `data/next_month/` | 7교시에 쓰는 11월 말까지의 데이터 |

## Data 플러그인 (4교시)

Data 플러그인은 공식 방법으로 설치한다. 터미널(데스크톱 앱은 앱 안의 터미널)에서:

```bash
claude plugin marketplace add anthropics/knowledge-work-plugins
claude plugin install data@knowledge-work-plugins
```

설치한 스킬은 `/data:analyze`처럼 부른다. D2와 D3에서는 `vendor/`의 고정본을 내 저장소에 복사해 고친다.

## 도구 (내 저장소 폴더 안에서 실행)

| 명령 | 하는 일 |
|---|---|
| `python ../di-kit/tools/setup_check.py` | 설치 확인 |
| `python ../di-kit/tools/install_data_skills.py` | 대비용. 플러그인 설치가 막혔을 때만 고정본을 `.claude/skills/`에 복사한다 |
| `python ../di-kit/tools/next_month.py` | 한 달 뒤 데이터로 바꾸기 (7교시). `--restore`로 되돌린다 |
| `python ../di-kit/tools/submit.py D1` | 만든 것 확인 |
| `python ../di-kit/tools/submit.py D1 --push` | 커밋하고 GitHub에 올리기 (제출) |
