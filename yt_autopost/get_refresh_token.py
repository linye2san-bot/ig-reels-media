"""第一次授權小幫手：印出授權網址，貼回 code 換 refresh_token。只用 requests。"""
import urllib.parse, requests

CLIENT_ID = input("CLIENT_ID: ").strip()
CLIENT_SECRET = input("CLIENT_SECRET: ").strip()
REDIRECT = "urn:ietf:wg:oauth:2.0:oob"
SCOPE = "https://www.googleapis.com/auth/youtube.upload"
url = ("https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
    "client_id": CLIENT_ID, "redirect_uri": REDIRECT,
    "response_type": "code", "scope": SCOPE,
    "access_type": "offline", "prompt": "consent"}))
print("\n1. 開啟下面網址，選要上傳的頻道，允許後複製 code：\n")
print(url + "\n")
code = input("2. 貼上 code: ").strip()
r = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": CLIENT_ID, "client_secret": CLIENT_SECRET,
    "code": code, "redirect_uri": REDIRECT, "grant_type": "authorization_code",
}, timeout=30)
print(r.status_code, r.text)
j = r.json()
if "refresh_token" in j:
    print("\n把下面存進 .env 的 REFRESH_TOKEN：\n" + j["refresh_token"])
else:
    print("\n沒拿到 refresh_token，請重跑並確認選了正確頻道且按了允許")
