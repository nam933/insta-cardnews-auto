#!/usr/bin/env python3
"""
Instagram 장기 액세스 토큰(60일)을 갱신하고,
새 토큰 값으로 GitHub Actions Secret(IG_ACCESS_TOKEN)을 자동 업데이트한다.

필요한 환경변수:
  IG_ACCESS_TOKEN   : 현재 장기 액세스 토큰
  GH_PAT            : GitHub Personal Access Token (해당 저장소 Secrets 쓰기 권한 필요)
  GITHUB_REPOSITORY : "owner/repo" (GitHub Actions가 자동 설정)
"""
import base64
import os
import sys

import requests
from nacl import encoding, public

GRAPH = "https://graph.instagram.com"


def env(name):
    v = os.environ.get(name)
    if not v:
        print(f"[에러] 환경변수 {name} 가 설정되지 않았습니다.", file=sys.stderr)
        sys.exit(1)
    return v


def refresh_ig_token(current_token):
    resp = requests.get(
        f"{GRAPH}/refresh_access_token",
        params={"grant_type": "ig_refresh_token", "access_token": current_token},
        timeout=30,
    )
    data = resp.json()
    if "access_token" not in data:
        raise RuntimeError(f"토큰 갱신 실패: {data}")
    return data["access_token"], data.get("expires_in")


def encrypt_secret(public_key: str, secret_value: str) -> str:
    pk = public.PublicKey(public_key.encode("utf-8"), encoding.Base64Encoder())
    sealed_box = public.SealedBox(pk)
    encrypted = sealed_box.encrypt(secret_value.encode("utf-8"))
    return base64.b64encode(encrypted).decode("utf-8")


def update_github_secret(repo, pat, secret_name, secret_value):
    headers = {
        "Authorization": f"Bearer {pat}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    key_resp = requests.get(
        f"https://api.github.com/repos/{repo}/actions/secrets/public-key",
        headers=headers,
        timeout=30,
    )
    key_resp.raise_for_status()
    key_data = key_resp.json()

    encrypted_value = encrypt_secret(key_data["key"], secret_value)

    put_resp = requests.put(
        f"https://api.github.com/repos/{repo}/actions/secrets/{secret_name}",
        headers=headers,
        json={"encrypted_value": encrypted_value, "key_id": key_data["key_id"]},
        timeout=30,
    )
    if put_resp.status_code not in (201, 204):
        raise RuntimeError(f"Secret 업데이트 실패: {put_resp.status_code} {put_resp.text}")


def main():
    current_token = env("IG_ACCESS_TOKEN")
    gh_pat = env("GH_PAT")
    repo = env("GITHUB_REPOSITORY")

    new_token, expires_in = refresh_ig_token(current_token)
    print(f"[정보] 새 토큰 발급됨. {expires_in}초 후 만료 예정")

    update_github_secret(repo, gh_pat, "IG_ACCESS_TOKEN", new_token)
    print("[성공] GitHub Secret(IG_ACCESS_TOKEN) 업데이트 완료")


if __name__ == "__main__":
    main()
