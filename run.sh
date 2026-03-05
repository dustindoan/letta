#!/usr/bin/env bash
# Letta server — self-hosted with API key auth
# Port: 8283 (default)
set -euo pipefail
cd "$(dirname "$0")"

LETTA_SERVER_PASSWORD="${LETTA_SERVER_PASSWORD:-letta-local-dev}" \
uv run letta server --port 8283 --secure 2>&1 | tee /tmp/letta-server.log
