#!/usr/bin/env python3
"""
queue/latest/manifest.json 을 읽어서 Instagram Graph API로
캐러셀(카드뉴스) 게시물을 자동 게시한다.

manifest.json 형식:
{
  "caption": "게시글 본문(해시태그 포함)",
  "images": ["slide_01.png", "slide_02.png", ...]
}

필요한 환경변수:
  IG_ACCESS_TOKEN : Instagram 장기 액세스 토큰
  IG_USER_ID      : Instagram 비즈니스 계정 ID
  GITHUB_REPOSITORY : "owner/repo" (GitHub Actions가 자동 설정)
  GITHUB_SHA        : 커밋 SHA (GitHub Actions가 자동 설정, 이미지 raw URL 고정용)
"""
import json
import os
import sys
import time
import requests

GRAPH = "https://graph.instagram.com/v21.0"


def env(name):
    v = os.environ.get(name)
    if not v:
        print(f"[에러] 환경변수 {name} 가 설정되지 않았습니다.", file=sys.stderr)
        sys.exit(1)
    return v


def wait_for_raw_available(url, tries=10, delay=6):
    """raw.githubusercontent.com 전파 지연 대비 재시도"""
    for i in range(tries):
        try:
            r = requests.head(url, timeout=10)
            if r.status_code == 200:
                return True
        except requests.RequestException:
            pass
        time.sleep(delay)
    return False


def create_carousel_item(user_id, token, image_url):
    resp = requests.post(
        f"{GRAPH}/{user_id}/media",
        data={
            "image_url": image_url,
            "is_carousel_item": "true",
            "access_token": token,
        },
        timeout=60,
    )
    data = resp.json()
    if "id" not in data:
        raise RuntimeError(f"카드 아이템 생성 실패: {data}")
    return data["id"]


def create_carousel_container(user_id, token, children_ids, caption):
    resp = requests.post(
        f"{GRAPH}/{user_id}/media",
        data={
            "media_type": "CAROUSEL",
            "children": ",".join(children_ids),
            "caption": caption,
            "access_token": token,
        },
        timeout=60,
    )
    data = resp.json()
    if "id" not in data:
        raise RuntimeError(f"캐러셀 컨테이너 생성 실패: {data}")
    return data["id"]


def publish(user_id, token, creation_id):
    resp = requests.post(
        f"{GRAPH}/{user_id}/media_publish",
        data={"creation_id": creation_id, "access_token": token},
        timeout=60,
    )
    data = resp.json()
    if "id" not in data:
        raise RuntimeError(f"게시 실패: {data}")
    return data["id"]


def main():
    token = env("IG_ACCESS_TOKEN")
    user_id = env("IG_USER_ID")
    repo = env("GITHUB_REPOSITORY")
    sha = env("GITHUB_SHA")

    manifest_path = "queue/latest/manifest.json"
    if not os.path.exists(manifest_path):
        print(f"[에러] {manifest_path} 를 찾을 수 없습니다.", file=sys.stderr)
        sys.exit(1)

    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)

    caption = manifest["caption"]
    images = manifest["images"]
    if not images:
        print("[에러] manifest에 이미지가 없습니다.", file=sys.stderr)
        sys.exit(1)

    base_url = f"https://raw.githubusercontent.com/{repo}/{sha}/queue/latest/"

    print(f"[정보] {len(images)}장 캐러셀 게시 시작")
    children_ids = []
    for name in images:
        image_url = base_url + name
        print(f"  - {image_url} 준비 확인 중...")
        if not wait_for_raw_available(image_url):
            print(f"[에러] 이미지 URL이 아직 공개적으로 접근 불가능합니다: {image_url}", file=sys.stderr)
            sys.exit(1)
        item_id = create_carousel_item(user_id, token, image_url)
        print(f"    -> 카드 아이템 생성됨: {item_id}")
        children_ids.append(item_id)
        time.sleep(2)

    container_id = create_carousel_container(user_id, token, children_ids, caption)
    print(f"[정보] 캐러셀 컨테이너 생성됨: {container_id}")

    time.sleep(5)  # 컨테이너 처리 대기

    media_id = publish(user_id, token, container_id)
    print(f"[성공] 게시 완료! media_id={media_id}")


if __name__ == "__main__":
    main()
