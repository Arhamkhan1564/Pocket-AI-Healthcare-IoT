#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
revision=e21043de47adc07d26e7bcf5fc85a7f6524e780a
if [[ -e upstream ]]; then
  echo "upstream already exists; refusing to overwrite your work." >&2
  exit 1
fi
# Do not download the previous APKs/model binaries via Git LFS.
export GIT_LFS_SKIP_SMUDGE=1
git clone --filter=blob:none --no-checkout https://github.com/Arhamkhan1564/Pocket-ai.git upstream
git -C upstream checkout --detach "$revision"
git -C upstream rev-parse HEAD
echo "Baseline checked out. Read upstream/documentation/DEVELOPMENT.md."
