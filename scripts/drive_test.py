#!/usr/bin/env python3
"""드라이브 이미지를 인스타가 받는지 확인하는 테스트. 게시는 하지 않는다."""
import json
import os
import time
import requests

GRAPH = "https://graph.instagram.com/v21.0"
FID = "17Psl09xFRdqbzCxgDGYTVPqn89g0WPf8"
URLS = {
    "lh3": f"https://lh3.googleusercontent.com/d/{FID}",
    "usercontent": f"https://drive.usercontent.google.com/download?id={FID}&export=download",
    "uc": f"https://drive.google.com/uc?export=download&id={FID}",
}
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "")
USER = os.environ.get("IG_USER_ID", "")


def call(method, path, **params):
    params["access_token"] = TOKEN
    kw = {"data": params} if method == "POST" else {"params": params}
    try:
        r = requests.request(method, f"{GRAPH}/{path}", timeout=90, **kw)
        return {"http": r.status_code, "body": r.json()}
    except Exception as e:
        return {"error": type(e).__name__}


out = {"token_set": bool(TOKEN), "user_set": bool(USER)}
if TOKEN and USER:
    me = call("GET", "me", fields="user_id")
    out["token_check"] = {"http": me.get("http"), "error": me.get("error") or me.get("body", {}).get("error")}
    for name, url in URLS.items():
        r = {"create": call("POST", f"{USER}/media", image_url=url, is_carousel_item="true")}
        cid = r["create"].get("body", {}).get("id")
        if cid:
            for _ in range(24):
                r["status"] = call("GET", cid, fields="status_code,status")
                if r["status"].get("body", {}).get("status_code") not in (None, "IN_PROGRESS"):
                    break
                time.sleep(5)
        out[name] = r

text = json.dumps(out, ensure_ascii=False, indent=2)
for secret in (TOKEN, USER):
    if secret:
        text = text.replace(secret, "***")
with open("drive_test_result.json", "w", encoding="utf-8") as f:
    f.write(text + "\n")
