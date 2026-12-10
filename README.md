# insta-cardnews-auto

인스타그램 카드뉴스 자동 게시 파이프라인.

- `queue/latest/` — 게시할 카드뉴스 이미지(`slide_XX.png`)와 `manifest.json`(캡션 + 이미지 목록)
- 이 폴더에 새 내용이 push되면 `.github/workflows/publish.yml`이 자동 실행되어 Instagram에 캐러셀 게시물로 업로드됨
- `.github/workflows/refresh_token.yml`이 매주 월요일 자동으로 Instagram 액세스 토큰을 갱신함

## 필요한 GitHub Secrets

| Secret | 설명 |
|---|---|
| `IG_ACCESS_TOKEN` | Instagram 장기 액세스 토큰 |
| `IG_USER_ID` | Instagram 비즈니스 계정 ID |
| `GH_PAT` | 이 저장소의 Secrets를 쓸 수 있는 GitHub Personal Access Token (토큰 자동 갱신용) |

## 수동 실행

Actions 탭에서 "Publish Instagram Carousel" 워크플로우를 `workflow_dispatch`로 수동 실행할 수도 있음.

## 문서

- [docs/token-guide.md](docs/token-guide.md) — Instagram 토큰·계정 ID·GH_PAT 발급 방법
- [docs/auto-operation.md](docs/auto-operation.md) — 13개 기획 스킬 + ig-mcp 자동 운영 구성안
