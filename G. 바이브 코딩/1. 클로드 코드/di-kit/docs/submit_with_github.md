# GitHub 저장소로 제출하기

이 모듈의 제출은 **내 GitHub 저장소에 올리는 것(push)**이다. 5일 동안 같은 저장소에 계속 올린다. 강사는 그 저장소를 본다.

## 처음 한 번 (개강 전 사전 과제)

받을 것은 두 가지다. 둘 다 GitHub에서 받는다.

| 무엇 | 어떻게 받나 | 내가 올리나 |
|---|---|---|
| 내 저장소 `di-pipeline` | 템플릿으로 **내 Private 저장소를 만든다** | 올린다 (제출) |
| 수업 키트 `di-kit` | 강사의 저장소를 **복사해 온다(clone)**. 매일 아침 업데이트(pull) | 올리지 않는다 |

### 1. 작업 폴더 만들기
두 폴더를 나란히 둘 작업 폴더를 하나 만들고, 터미널에서 그 폴더로 이동한다.

```
작업 폴더/
├── di-pipeline/   내 저장소
└── di-kit/        수업 키트
```

### 2. 수업 키트 받기
작업 폴더에서 실행한다. 저장소 주소는 강사가 알려 준다.

```bash
git clone <di-kit 저장소 주소> di-kit
```

### 3. 내 저장소 만들기

**방법 A. 템플릿으로 만들기 (기본)**
1. 템플릿 저장소 페이지에서 **Use this template → Create a new repository**를 누른다.
2. 이름은 `di-pipeline`, 공개 범위는 **Private**으로 만든다.
3. 작업 폴더에서 내 컴퓨터로 가져온다.

```bash
git clone https://github.com/<내 계정>/di-pipeline.git
```

**방법 B. zip으로 만들기 (템플릿을 쓸 수 없을 때)**
1. 강사가 올려 둔 `di-pipeline_d1.zip`을 작업 폴더에 풀어 `di-pipeline` 폴더를 만든다.
2. GitHub에서 **New repository**로 `di-pipeline`을 **Private**, 빈 저장소(README 추가 안 함)로 만든다.
3. `di-pipeline` 폴더 안에서 차례로 실행한다.

```bash
git init
```

```bash
git add -A
```

```bash
git commit -m "start"
```

```bash
git branch -M main
```

```bash
git remote add origin https://github.com/<내 계정>/di-pipeline.git
```

```bash
git push -u origin main
```

처음 올릴 때 GitHub 로그인 창이 뜨면 로그인한다.

### 4. 공통
1. 내 저장소의 **Settings → Collaborators**에서 강사 계정을 초대한다. (강사 계정은 따로 안내한다)
2. 내 저장소 주소를 강사가 안내한 곳에 한 번 적어 낸다.
3. `di-pipeline` 폴더 안에서 확인한다. 모든 줄이 ✓면 준비가 끝났다.

```bash
python ../di-kit/tools/setup_check.py
```

## 매일 아침: 수업 키트 업데이트

키트에는 그날의 과제(`tasks/D2.md` 등)와 도구가 날마다 더해진다. 수업을 시작하기 전에 `di-pipeline` 폴더 안에서 실행한다.

```bash
git -C ../di-kit pull
```

- **키트 안의 파일은 고치지 않는다.** 고치면 업데이트가 충돌한다. 고쳐 쓰고 싶은 것(예: D2의 Data 스킬)은 내 저장소로 복사해서 고친다.
- 충돌이 나면 `di-kit` 폴더를 지우고 2단계(`git clone`)를 다시 한다. 내 저장소는 건드리지 않으니 잃는 것이 없다.
- GitHub에서 받을 수 없을 때는 강사가 올려 둔 그날의 `di-kit_dN.zip`(예: `di-kit_d2.zip`)을 받아 `di-kit` 폴더를 통째로 바꾼다.

## 매일 제출하기

만든 것을 확인한다. 교시가 끝날 때마다 실행해도 된다.

```bash
python ../di-kit/tools/submit.py D1
```

제출한다. 커밋하고 GitHub에 올린다.

```bash
python ../di-kit/tools/submit.py D1 --push
```

Claude에게 시켜도 된다. "지금까지 한 것을 커밋하고 GitHub에 올려 줘"라고 하면 확인창이 뜬다. 무엇을 올리는지 읽고 허락한다.

- 하루에 여러 번 올려도 된다. **7교시가 끝났을 때 올라가 있는 것**이 그날의 제출물이다.
- 올린 뒤 GitHub 저장소 페이지를 새로 고쳐 파일이 보이는지 확인한다.

## 올라가지 않는 것

`.gitignore`에 적힌 것은 올라가지 않는다: 2교시 연습 폴더 `practice/`, 7교시 데이터 보관본 `input/data_before/`.

수업 키트(`di-kit/`)는 내 저장소 **밖**, 같은 작업 폴더에 둔다. 그래서 내 저장소에 올라가지 않는다.

```
작업 폴더/
├── di-pipeline/   내 저장소 (GitHub에 올린다)
└── di-kit/        수업 키트 (과제, 참고 문서, 예시 스킬, 도구, 다음 달 데이터)
```

도구는 내 저장소 폴더 안에서 `python ../di-kit/tools/...`로 실행한다.

## 자주 막히는 곳

| 증상 | 해결 |
|---|---|
| `push`에서 로그인을 계속 묻거나 거절된다 | GitHub CLI를 설치하고 `gh auth login`을 실행한다. 또는 Claude에게 오류 메시지를 보여 주고 묻는다 |
| `remote origin already exists` | 이미 연결되어 있다. `git remote get-url origin`으로 주소가 내 저장소인지 확인한다 |
| `rejected ... fetch first` | GitHub에서 직접 고친 것이 있다. `git pull --rebase` 뒤 다시 올린다 |
| 올렸는데 GitHub에 안 보인다 | 다른 계정이나 다른 저장소에 올렸을 수 있다. `git remote get-url origin`을 확인한다 |
| `git -C ../di-kit pull`에서 충돌이 난다 | 키트 안의 파일을 고친 것이다. `di-kit` 폴더를 지우고 `git clone`을 다시 한다 |
