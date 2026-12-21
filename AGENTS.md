# AGENTS.md (.github)

**작업 전에 [DeteCam/docs의 AGENTS.md](https://github.com/DeteCam/docs/blob/main/AGENTS.md)를 먼저 끝까지 읽는다.** 목표, 요구사항, 문서 규칙은 그 파일이 기준이다. 처음 온 AI 에이전트는 [에이전트 길잡이](https://github.com/DeteCam/docs/blob/main/에이전트_길잡이.md)로 시작하고, 설계가 왜 지금 모양이 됐는지는 [지금_설계까지_온_길.md](https://github.com/DeteCam/docs/blob/main/지금_설계까지_온_길.md)에서 본다.

이 저장소는 DeteCam 조직의 공통 파일을 둔다.

| 파일 | 하는 일 |
|---|---|
| `profile/README.md` | 조직 첫 화면(github.com/DeteCam)에 보이는 소개 |
| `CONTRIBUTING.md` | 모든 저장소의 커밋 · 브랜치 · PR · 이슈 · 파일 이름 규칙 |
| `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/` | 조직 전체의 PR 양식과 이슈 양식 넷(기능 · 버그 · 실험 · 작업) |
| `workflow-templates/commit-lint.yml` | 커밋 · PR 제목 검사 틀. docs · receiver · ai · app 저장소의 `.github/workflows/commit-lint.yml`이 이 틀을 따른다 |

이 저장소에만 해당하는 규칙:

1. 이 저장소의 파일은 조직의 **모든 저장소**에 적용된다. 규칙을 바꾸면 그 규칙을 말하는 docs AGENTS.md · 다른 저장소의 AGENTS.md와 어긋나지 않는지 같은 변경 묶음에서 맞춘다. 충돌하면 docs AGENTS.md가 우선한다.
2. 커밋 제목 검사 틀(`workflow-templates/commit-lint.yml`)을 바꾸면 docs · receiver · ai · app 저장소에 깔린 `.github/workflows/commit-lint.yml`도 같이 고친다. 허용하는 종류 · 범위는 CONTRIBUTING 2절과 맞춘다.
3. 조직 첫 화면(`profile/README.md`)에는 실측하지 않은 성능 숫자를 넣지 않는다. 시뮬레이션 값을 적을 때는 "계산값"을 붙인다.
4. 커밋 범위는 `profile`을 쓰고, 맨 위 문서만 고칠 때는 범위를 빼도 된다(CONTRIBUTING 2절).
5. 커밋 · 이슈 · PR에 AI 도구 흔적을 남기지 않는다.
