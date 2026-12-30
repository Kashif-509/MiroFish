"""Print remaining Google Cloud credit fields. Does not print the access token."""
import json
import subprocess
import urllib.error
import urllib.request

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
ACCT = "01D96E-AF7960-46FCD7"
PROJECT = "gen-lang-client-0840469163"
URLS = [
    f"https://cloudcommerceconsumerprocurement.googleapis.com/v1alpha1/billingAccounts/{ACCT}/orders",
    f"https://cloudbilling.googleapis.com/v1/billingAccounts/{ACCT}/projects",
    f"https://cloudbilling.googleapis.com/v1beta/billingAccounts/{ACCT}/locations/global/costTables",
]


def token() -> str:
    return subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()


def main() -> None:
    hdr = {
        "Authorization": "Bearer " + token(),
        "x-goog-user-project": PROJECT,
    }
    for url in URLS:
        req = urllib.request.Request(url, headers=hdr)
        try:
            body = urllib.request.urlopen(req, timeout=60).read().decode()
            print("OK", url)
            print(body[:2000])
        except urllib.error.HTTPError as exc:
            snippet = exc.read()[:250].decode("utf-8", "replace").replace("\n", " ")
            print("FAIL", exc.code, url)
            print(snippet)
        print("---")
    req = urllib.request.Request(
        "https://cloudbilling.googleapis.com/$discovery/rest?version=v1",
        headers={"Authorization": "Bearer " + token()},
    )
    try:
        doc = json.loads(urllib.request.urlopen(req, timeout=90).read().decode())
    except urllib.error.HTTPError as exc:
        print("DISC_FAIL", exc.code)
        return
    hits = []
    for rname, res in doc.get("resources", {}).items():
        for m, spec in res.get("methods", {}).items():
            blob = f"{rname} {m} {spec.get('path','')} {spec.get('description','')}".lower()
            if any(k in blob for k in ("credit", "trial", "balance", "promotion", "grant")):
                hits.append(f"{rname}.{m} {spec.get('path','')}")
    print("DISC_HITS")
    print("\n".join(hits) or "none")


if __name__ == "__main__":
    main()
