#!/bin/bash
set -euxo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq python3 curl apt-transport-https ca-certificates gnupg
if ! command -v gsutil >/dev/null 2>&1; then
  echo "deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main" > /etc/apt/sources.list.d/google-cloud-sdk.list
  curl -fsSL https://packages.cloud.google.com/apt/doc/apt-key.gpg | gpg --dearmor -o /usr/share/keyrings/cloud.google.gpg
  apt-get update -qq && apt-get install -y -qq google-cloud-cli
fi
SCENE_IDS=$(curl -sf -H "Metadata-Flavor: Google" "http://metadata.google.internal/computeMetadata/v1/instance/attributes/SCENE_IDS")
WORKER_NAME=$(curl -sf -H "Metadata-Flavor: Google" "http://metadata.google.internal/computeMetadata/v1/instance/attributes/WORKER_NAME")
mkdir -p /opt/ai_unlocked_ep02
gsutil -m cp "gs://ai-agents-5hr-707337266946/ai_unlocked_ep02/code/*" /opt/ai_unlocked_ep02/
cd /opt/ai_unlocked_ep02
export GCLOUD=gcloud
nohup python3 cloud_ai_unlocked_veo_worker_ep02.py "$SCENE_IDS" "$WORKER_NAME" >> /var/log/veo_ep02_worker.log 2>&1 &
echo "STARTED $!" >> /var/log/veo_ep02_worker.log