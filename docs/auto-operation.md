# 인스타그램 자동 운영 구성안

기존 카드뉴스 자동 게시 파이프라인에 **콘텐츠 기획 스킬 13개**와 **ig-mcp**(Claude ↔ 인스타 연결)를 더한 구성.
모두 MIT 무료, Instagram 공식 API 사용 (사용료 없음).

## 구조
```
[기획·문구]  instagram-agent-skill (13개 스킬)
     ↓  사용자 승인
[게시]      ① 이 저장소 queue/latest/ push → GitHub Actions 자동 업로드
            ② 또는 ig-mcp로 Claude에서 바로 업로드
[운영]      ig-mcp: 댓글·DM·인사이트
[토큰]      refresh_token.yml 매주 자동 갱신
```

## 사용 도구
| 도구 | 역할 | 링크 |
|---|---|---|
| instagram-agent-skill | 기획·캡션·캐러셀·댓글/DM 문구·성과 분석 (게시는 안 함) | https://github.com/Jakeschincariol/instagram-agent-skill |
| ig-mcp | 업로드·댓글·DM·인사이트를 Claude에서 실행 | https://github.com/jlbadano/ig-mcp |
| 이 저장소 | 카드뉴스 캐러셀 자동 게시 + 토큰 자동 갱신 | – |

## 설치 순서 (사용자 PC)
1. 토큰 발급 → [token-guide.md](token-guide.md)
2. 스킬 설치
   ```bash
   git clone https://github.com/Jakeschincariol/instagram-agent-skill.git
   cp -r instagram-agent-skill/skills/ig-* ~/.claude/skills/
   ```
3. ig-mcp 연결 (Python 3.10+, Node 필요)
   ```bash
   claude mcp add instagram \
     -e INSTAGRAM_AUTH_MODE=instagram_login \
     -e INSTAGRAM_ACCESS_TOKEN=발급토큰 \
     -e INSTAGRAM_USER_ID=계정ID \
     -- npx -y @jlbadano/ig-mcp
   ```
4. 확인: Claude에서 "인스타 토큰 유효한지 확인해줘" → `validate_access_token` 실행됨

## 행사 프로모션 운영 흐름
| 시점 | 스킬 | 실행 |
|---|---|---|
| 행사 기획 | `/ig-plan` 주간 게시 계획 | – |
| 게시 준비 | `/ig-carousel`, `/ig-caption`, `/ig-human` | 카드뉴스 → `queue/latest/` push |
| 릴스 | `/ig-reel` 대본·자막 | ig-mcp 업로드 |
| 게시 후 | `/ig-reply` 댓글 분류·답글 | ig-mcp 댓글 답글 |
| 구매 문의 | `/ig-dm` 키워드 DM | ig-mcp DM 발송 |
| 행사 종료 | `/ig-audit` 성과 분석 | ig-mcp 인사이트 |

## 제한·주의
- 게시 한도: 24시간 100개 (API 무료)
- 이미지는 **공개 URL** 필요 → 이 저장소는 raw.githubusercontent.com 주소를 쓰므로 **저장소가 공개(public)여야** 동작함. 비공개 저장소면 Meta가 이미지를 못 가져와 게시 실패
- 해시태그: 스킬 기준 게시물당 **5개 권장**
- DM 기능은 Meta 추가 심사가 필요할 수 있음
- 해시태그 검색은 Instagram 로그인 방식에서 지원 안 됨
- 자동 발송 전 항상 사람이 확인 (스킬·ig-mcp 모두 승인 후 실행 구조)
