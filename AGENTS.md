# .github 작업 규칙

> **이 문서로 알 수 있는 것**: 조직 공통 파일을 고칠 때 지킬 규칙. 목표, 요구사항, 검증 · 문서 규칙은 [docs의 AGENTS.md](https://github.com/DeteCam/docs/blob/main/AGENTS.md)가 기준이다.

## 먼저 읽을 것

1. [docs README](https://github.com/DeteCam/docs/blob/main/README.md): 무엇을 만들고 어디까지 왔나
2. [docs AGENTS.md](https://github.com/DeteCam/docs/blob/main/AGENTS.md): 목표와 지킬 것
3. [할 일](https://github.com/DeteCam/docs/blob/main/할_일.md): 지금 할 일과 기다리는 것
4. [결정과 근거](https://github.com/DeteCam/docs/blob/main/design/결정과_근거.md): 왜 이 설계인가

파일마다 어디에 쓰이는지는 이 저장소의 [README](README.md)에 있다.

## 이 저장소의 규칙

1. **여기 있는 파일은 조직의 모든 저장소에 적용된다.** 규칙을 바꾸면 docs의 AGENTS.md와 어긋나지 않는지 보고, 어긋나면 함께 고친다.
2. **조직 첫 화면(`profile/README.md`)은 docs README를 따른다.** 상태, 목표, 저장소 목록이 docs README에서 바뀌면 첫 화면도 고친다.
3. 첫 화면에는 실측하지 않은 값을 성능처럼 적지 않는다. 시뮬레이션 값은 "계산값"이라고 밝히고 조건을 함께 적는다.
4. 첫 화면의 링크와 그림은 `https://`로 시작하는 전체 주소로 쓴다. 상대 경로는 조직 화면에서 열리지 않는다.
5. 커밋 제목 검사 틀(`workflow-templates/commit-lint.yml`)을 바꾸면 각 저장소의 `.github/workflows/commit-lint.yml`도 같이 고친다. docs, receiver, ai, app, server, papers와 이 저장소다. 허용하는 종류와 글자 수는 [CONTRIBUTING 2절](CONTRIBUTING.md#2-커밋-제목)과 맞춘다. 검사 파일들이 이 절 번호를 가리키므로 번호도 바꾸지 않는다.
6. 문서 검사(`check-docs.yml`과 `tools/check_docs.py`)는 다른 저장소가 이 저장소의 main에서 바로 가져다 쓴다. 고치면 모든 저장소의 검사가 바뀌므로 `python3 tools/test_check_docs.py`를 먼저 통과시킨다.
7. 커밋 범위는 맨 위 폴더 이름(`profile`, `tools`)이다. 맨 위 문서나 양식만 고칠 때는 범위를 뺀다.
8. 커밋, 이슈, PR에 AI 도구 흔적을 남기지 않는다.
