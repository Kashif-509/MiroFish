import subprocess
import urllib.error
import urllib.request
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
ACCOUNT = "01D96E-AF7960-46FCD7"
PROJECT = "gen-lang-client-0840469163"
token = subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()
urls = [
    f"https://cloudbilling.googleapis.com/v1/billingAccounts/{ACCOUNT}",
    f"https://cloudbilling.googleapis.com/v1beta/billingAccounts/{ACCOUNT}",
    f"https://cloudbilling.googleapis.com/v1/billingAccounts/{ACCOUNT}/credits",
    f"https://cloudbilling.googleapis.com/v1beta/billingAccounts/{ACCOUNT}/credits",
    f"https://cloudbilling.googleapis.com/v1beta/billingAccounts/{ACCOUNT}/creditDetails",
    f"https://billingbudgets.googleapis.com/v1/billingAccounts/{ACCOUNT}/budgets",
    f"https://cloudbilling.googleapis.com/v1/billingAccounts/{ACCOUNT}/invoices",
    f"https://cloudcommerceconsumerprocurement.googleapis.com/v1/billingAccounts/{ACCOUNT}/orders",
]
lines = []
for url in urls:
    req = urllib.request.Request(
        url,
        headers={"Authorization": "Bearer " + token},
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            body = resp.read().decode("utf-8", "replace")[:5000]
            lines.append(f"OK {resp.status} {url}\n{body}\n")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:1200]
        lines.append(f"ERR {exc.code} {url}\n{body}\n")
    except Exception as exc:
        lines.append(f"EXC {type(exc).__name__} {url}\n{exc}\n")
Path(r"D:\Projects\AI\gogole cloud\billing_probe.txt").write_text("\n".join(lines), encoding="utf-8")
print("WROTE", len(lines))
