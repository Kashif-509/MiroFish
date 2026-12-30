import subprocess
import urllib.error
import urllib.request
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
ACCOUNT = "01D96E-AF7960-46FCD7"
token = subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()
paths = [
    f"https://cloudbilling.googleapis.com/v1/billingAccounts/{ACCOUNT}/accountBalance",
    f"https://cloudbilling.googleapis.com/v1beta/billingAccounts/{ACCOUNT}/billingAccountCredits",
    f"https://cloudbilling.googleapis.com/v1/billingAccounts/{ACCOUNT}/promotionalCredits",
    f"https://cloudbilling.googleapis.com/v1beta/billingAccounts/{ACCOUNT}:queryCredits",
    f"https://cloudbilling.googleapis.com/v2/billingAccounts/{ACCOUNT}",
]
lines = []
for url in paths:
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read().decode("utf-8", "replace")[:1500]
            lines.append(f"OK {resp.status} {url}\n{body}\n")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:400].replace("\n", " ")
        lines.append(f"ERR {exc.code} {url} {body}\n")
Path(r"D:\Projects\AI\gogole cloud\billing_probe2.txt").write_text("\n".join(lines), encoding="utf-8")
print("DONE")
