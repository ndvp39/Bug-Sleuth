#!/usr/bin/env bash
# Run this script INSIDE the Docker container to check out tqdm bug #1
# and compile its isolated Python 3.6 environment.
#
# Usage (from inside the container):
#   setup_bug.sh
#
# After this script completes, /workspace/tqdm contains the buggy tqdm
# source. The data/ mount on the host will reflect the same files.

set -euo pipefail

PROJECT="tqdm"
BUG_ID="1"
BUGGY_VERSION="0"   # 0 = buggy, 1 = fixed
WORKDIR="/workspace"

echo "==> Checking out ${PROJECT} bug #${BUG_ID} (buggy version)..."
bugsinpy-checkout -p "${PROJECT}" -i "${BUG_ID}" -v "${BUGGY_VERSION}" -w "${WORKDIR}"

echo "==> Compiling isolated environment..."
cd "${WORKDIR}/${PROJECT}"
bugsinpy-compile

echo "==> Running failing tests to confirm bug is present (expected: FAIL)..."
bugsinpy-test || true

echo ""
echo "Setup complete. Buggy tqdm source is at: ${WORKDIR}/${PROJECT}"
echo "From the host, the source is readable at: data/tqdm/"
