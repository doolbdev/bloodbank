#!/usr/bin/env bash
# Shared fixtures and assertions for isolated BloodBank CLI end-to-end tests.

file_sha256() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | awk '{print $1}'
  else
    shasum -a 256 "$1" | awk '{print $1}'
  fi
}

file_mode() {
  if stat -c '%a' "$1" >/dev/null 2>&1; then
    stat -c '%a' "$1"
  else
    stat -f '%Lp' "$1"
  fi
}

setup_e2e_env() {
  ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
  BIN="${BLOODBANK_BIN:-$ROOT/build/bloodbank}"
  DATA_DIR="$ROOT/site/api/v1"
  TMP="$(mktemp -d)"
  OUT_FILE="$TMP/stdout"
  ERR_FILE="$TMP/stderr"
  BB_HOME="$TMP/bb-home"
  MOCK_BIN="$TMP/mock-bin"
  BAD_DATA="$TMP/bad-data"
  CURL_LOG="$TMP/curl.log"
  mkdir -p "$MOCK_BIN" "$BAD_DATA"

  cp "$DATA_DIR/apps.json" "$DATA_DIR/incumbents.json" "$BAD_DATA/"
  printf '#!/bin/sh\necho "mock-bgrep-v1:$*"\n' > "$TMP/payload-v1.sh"
  printf '#!/bin/sh\necho "mock-bgrep-v2:$*"\n' > "$TMP/payload-v2.sh"
  printf '#!/bin/sh\necho "mock-tools:$*"\n' > "$TMP/payload-tools.sh"
  chmod 644 "$TMP/payload-v1.sh" "$TMP/payload-v2.sh" "$TMP/payload-tools.sh"

  SHA_V1="$(file_sha256 "$TMP/payload-v1.sh")"
  SHA_V2="$(file_sha256 "$TMP/payload-v2.sh")"
  SHA_TOOLS="$(file_sha256 "$TMP/payload-tools.sh")"
  ZERO_SHA="0000000000000000000000000000000000000000000000000000000000000000"

  cat > "$BAD_DATA/security.json" <<EOF
{
  "schema": 1,
  "snapshot": "2026-12-28",
  "policy": {
    "block": [
      {"app": "bjq", "reason": "test app block"},
      {"app": "bgrep", "versions": ["v0.0.1-bad"], "reason": "test version block"},
      {"sha256": "$ZERO_SHA", "reason": "test sha256 block"}
    ]
  }
}
EOF

  cat > "$MOCK_BIN/curl" <<EOF
#!/usr/bin/env bash
set -euo pipefail
echo "PATH=\$PATH" > "$CURL_LOG"
printf '%s\n' "\$@" >> "$CURL_LOG"
OUT="" PREV="" URL=""
for arg in "\$@"; do
  [[ "\$PREV" == "--output" ]] && OUT="\$arg"
  PREV="\$arg"
  URL="\$arg"
done
case "\$URL" in
  https://example.test/bgrep-v1) cp "$TMP/payload-v1.sh" "\$OUT" ;;
  https://example.test/bgrep-v2) cp "$TMP/payload-v2.sh" "\$OUT" ;;
  https://example.test/tools) cp "$TMP/payload-tools.sh" "\$OUT" ;;
  *) echo "unexpected url: \$URL" >&2; exit 22 ;;
esac
EOF
  chmod 755 "$MOCK_BIN/curl"

  export BLOODBANK_HOME="$BB_HOME"
  export BLOODBANK_DATA_DIR="$DATA_DIR"
  export PATH="$MOCK_BIN:$PATH"
}

assert_ok() {
  local desc="$1"
  shift
  if ! "$@" >"$OUT_FILE" 2>"$ERR_FILE"; then
    echo "FAIL (expected 0): $desc" >&2
    cat "$OUT_FILE" "$ERR_FILE" >&2
    exit 1
  fi
  echo "OK: $desc"
}

assert_fail() {
  local desc="$1"
  shift
  if "$@" >"$OUT_FILE" 2>"$ERR_FILE"; then
    echo "FAIL (expected nonzero): $desc" >&2
    cat "$OUT_FILE" "$ERR_FILE" >&2
    exit 1
  fi
  echo "OK (rejected): $desc"
}
