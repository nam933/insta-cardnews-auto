# Instagram 토큰 발급 가이드 (Instagram 로그인 방식)

이 저장소의 스크립트는 `graph.instagram.com`(Instagram 로그인 방식)을 사용한다.
**페이스북 페이지 없이** 인스타그램 계정만으로 연결된다. API 사용료는 무료.

## 준비물
- 인스타그램 **프로페셔널 계정** (비즈니스 또는 크리에이터)
  - 앱 → 설정 → 계정 유형 및 도구 → 프로페셔널 계정으로 전환
- Meta 개발자 계정 (developers.facebook.com, 페이스북 계정으로 가입)

## 1. Meta 앱 만들기
1. https://developers.facebook.com → **내 앱** → **앱 만들기**
2. 사용 사례: **Instagram에서 메시지 및 콘텐츠 관리** 선택
3. 앱 유형: **비즈니스** → 앱 이름 입력 → 만들기

## 2. Instagram API 설정
1. 앱 대시보드 → **Instagram** → **Instagram 비즈니스 로그인을 통한 API 설정**
2. 권한 확인 (아래 항목 추가)
   | 권한 | 용도 |
   |---|---|
   | `instagram_business_basic` | 계정 정보 조회 (필수) |
   | `instagram_business_content_publish` | 게시물 업로드 (필수) |
   | `instagram_business_manage_comments` | 댓글 읽기·답글 |
   | `instagram_business_manage_messages` | DM (추가 심사 필요할 수 있음) |
   | `instagram_business_manage_insights` | 성과 분석 |

## 3. 토큰 발급
1. 같은 화면 **액세스 토큰 생성** → **계정 추가** → 인스타그램 로그인 후 권한 허용
2. 계정 옆 **토큰 생성** 클릭 → 표시된 토큰 복사
   - 이 토큰이 **장기 토큰(약 60일)** 이다.
3. 앱이 "개발 모드"여도 **본인 계정**에는 정상 게시된다. 앱 검수는 다른 사람 계정을 연결할 때만 필요하다.

## 4. 계정 ID 확인
브라우저 주소창에 붙여넣기 (`토큰` 부분만 교체):
```
https://graph.instagram.com/v21.0/me?fields=user_id,username&access_token=토큰
```
결과의 `user_id` 값이 **계정 ID**다.

## 5. 등록할 곳
| 사용처 | 이름 | 값 |
|---|---|---|
| GitHub Secrets (자동 게시) | `IG_ACCESS_TOKEN` | 3번 토큰 |
| GitHub Secrets | `IG_USER_ID` | 4번 `user_id` |
| GitHub Secrets (자동 갱신) | `GH_PAT` | 아래 6번 |
| ig-mcp (Claude 연결) | `INSTAGRAM_ACCESS_TOKEN` / `INSTAGRAM_USER_ID` | 위와 같은 값 |

GitHub Secrets 위치: 저장소 → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**

## 6. GH_PAT 발급 (토큰 자동 갱신용)
1. GitHub → 프로필 → **Settings** → **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**
2. Repository access: **Only select repositories** → 이 저장소 선택
3. Permissions → **Secrets: Read and write**
4. 생성된 값을 `GH_PAT` Secret으로 등록

## 갱신
- `refresh_token.yml`이 매주 월요일 `IG_ACCESS_TOKEN`을 자동 갱신한다.
- 수동 갱신 (발급 후 24시간 이후부터 가능):
  ```
  https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=토큰
  ```
- ig-mcp(로컬 Claude)에 넣은 토큰은 자동 갱신되지 않는다. 50일쯤마다 위 주소로 새 토큰을 받아 다시 넣는다.

## 주의
- 토큰은 비밀번호와 같다. 채팅·문서·커밋에 붙여넣지 말 것.
- 비즈니스 계정 전환, 비밀번호 변경 시 토큰이 무효화될 수 있다 → 3번부터 다시.
