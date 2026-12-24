# DeteCam 조직 공통 파일

> **이 문서로 알 수 있는 것**: 이 저장소의 파일이 각각 어디에 쓰이는지.

DeteCam의 모든 저장소가 함께 쓰는 소개 글, 협업 규칙, PR · 이슈 양식을 둡니다. 무엇을 만드는 프로젝트인지는 [docs README](https://github.com/DeteCam/docs/blob/main/README.md)에서 읽습니다.

| 파일 | 쓰이는 곳 |
|---|---|
| [profile/README.md](profile/README.md) | 조직 첫 화면(github.com/DeteCam)의 소개 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 스펙, 커밋, 브랜치, PR, 이슈, 파일 이름 규칙 |
| [PR_처리_방법.md](PR_처리_방법.md) | 저장소 주인 쪽에서 팀원의 PR을 검사하고 합치거나 닫는 차례 |
| [PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md) | PR을 열 때 채우는 양식 |
| [CODEOWNERS](.github/CODEOWNERS) | PR이 올라오면 검토를 요청받을 사람. 저장소마다 하나씩 둡니다 |
| [ISSUE_TEMPLATE/](.github/ISSUE_TEMPLATE) | 이슈 양식 네 가지(기능, 버그, 실험 · 검증, 작업) |
| [workflow-templates/](workflow-templates) | 커밋과 PR의 제목을 보는 자동 검사 `commit-lint`의 틀 |
| [check-docs.yml](.github/workflows/check-docs.yml), [tools/](tools) | 문서를 보는 자동 검사 `check-docs`. 다른 저장소도 이 파일을 불러 씁니다 |
| [AGENTS.md](AGENTS.md) | 이 저장소를 고칠 때 지킬 규칙 |

문서 검사는 내 컴퓨터에서도 돌릴 수 있습니다. 깨진 링크, 내 컴퓨터의 경로, AI 도구 흔적을 찾습니다.

```
python3 tools/check_docs.py <검사할 저장소의 폴더>
```
