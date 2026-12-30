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
mkdir -p /opt/agent_skills
gsutil cp "gs://ai-agents-5hr-707337266946/agent_skills_tutorial/code/cloud_agent_skills_refs_worker.py" /opt/agent_skills/
cd /opt/agent_skills
export GCLOUD=gcloud
nohup python3 cloud_agent_skills_refs_worker.py >> /var/log/agent_skills_refs.log 2>&1 &
echo "STARTED_REFS $!" >> /var/log/agent_skills_refs.log