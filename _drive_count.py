import json, subprocess, urllib.parse, urllib.request
GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
tok = subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()
FOLDER = "AI Unlocked Long Form 4K"
q = f"mimeType='application/vnd.google-apps.folder' and name='{FOLDER}' and trashed=false"
url = "https://www.googleapis.com/drive/v3/files?q=" + urllib.parse.quote(q) + "&fields=files(id)"
req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}"})
with urllib.request.urlopen(req) as r:
    files = json.loads(r.read()).get("files", [])
if not files:
    print("DRIVE_COUNT 0"); raise SystemExit(0)
fid = files[0]["id"]
q2 = f"'{fid}' in parents and trashed=false"
url2 = "https://www.googleapis.com/drive/v3/files?q=" + urllib.parse.quote(q2) + "&fields=files(name,mimeType,size)&pageSize=100"
with urllib.request.urlopen(urllib.request.Request(url2, headers={"Authorization": f"Bearer {tok}"})) as r:
    allf = json.loads(r.read()).get("files", [])
    vids = [f for f in allf if "video" in f.get("mimeType", "")]
print("DRIVE_COUNT", len(vids))
for v in sorted(vids, key=lambda x: x["name"]):
    sz = int(v.get("size") or 0)
    print(f"  {v['name']} ({sz // (1024*1024)} MiB)")
with urllib.request.urlopen(urllib.request.Request(f"https://www.googleapis.com/drive/v3/files/{fid}?fields=webViewLink", headers={"Authorization": f"Bearer {tok}"})) as r:
    print("FOLDER", json.loads(r.read()).get("webViewLink", ""))