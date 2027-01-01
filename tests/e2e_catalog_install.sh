#!/usr/bin/env bash
# End-to-end checks for --verified/org metadata and fail-closed verified install.

run_catalog_and_install_tests() {
  assert_ok "list --verified" "$BIN" list --verified
  grep -qE "[1-9][0-9]* apps listed\." "$OUT_FILE"
  grep -q "verified:anomalyco" "$OUT_FILE"
  ! grep -q "community" "$OUT_FILE"

  assert_ok "list --official" "$BIN" list --official
  grep -qE "[1-9][0-9]* apps listed\." "$OUT_FILE"

  assert_ok "info bgrep" "$BIN" info bgrep
  grep -q "org:         Anomaly (verified)" "$OUT_FILE"

  assert_ok "compare bgrep leech" "$BIN" compare bgrep leech
  grep -q $'org\tAnomaly (verified)\tcyriltovena' "$OUT_FILE"

  assert_ok "search grep" "$BIN" search grep
  grep -q $'\tverified\tbgrep' "$OUT_FILE"

  for _ in 1 2 3 4 5; do
    "$BIN" transfuse | head -n 1 >/dev/null
  done
  echo "OK: transfuse handles closed stdout pipe (no SIGPIPE)"

  assert_fail "install without sha256" "$BIN" install bgrep
  assert_fail "install without url" "$BIN" install bgrep --sha256 "$SHA_V1"
  assert_fail "install http url" "$BIN" install bgrep --url http://example.test/bgrep-v1 --sha256 "$SHA_V1"
  assert_fail "install file url" "$BIN" install bgrep --url file:///etc/passwd --sha256 "$SHA_V1"
  assert_fail "install userinfo url" "$BIN" install bgrep --url https://user@example.test/bgrep-v1 --sha256 "$SHA_V1"
  assert_fail "install bad sha256" "$BIN" install bgrep --url https://example.test/bgrep-v1 --sha256 deadbeef
  assert_fail "install traversal id" "$BIN" install ../evil --url https://example.test/bgrep-v1 --sha256 "$SHA_V1"
  assert_fail "install bad bin name" "$BIN" install bgrep --url https://example.test/bgrep-v1 --sha256 "$SHA_V1" --bin ../x
  assert_fail "install bad version" "$BIN" install bgrep --url https://example.test/bgrep-v1 --sha256 "$SHA_V1" --version -bad
  assert_fail "block app" env BLOODBANK_DATA_DIR="$BAD_DATA" "$BIN" install bjq --url https://example.test/bgrep-v1 --sha256 "$SHA_V1"
  assert_fail "block version" env BLOODBANK_DATA_DIR="$BAD_DATA" "$BIN" install bgrep --url https://example.test/bgrep-v1 --sha256 "$SHA_V1" --version v0.0.1-bad
  assert_fail "block sha256" env BLOODBANK_DATA_DIR="$BAD_DATA" "$BIN" install bgrep --url https://example.test/bgrep-v1 --sha256 "$ZERO_SHA"
  test ! -e "$CURL_LOG"

  assert_fail "sha256 mismatch" "$BIN" install bgrep --url https://example.test/bgrep-v1 --sha256 "$SHA_V2"
  test ! -e "$BB_HOME/apps/bgrep/bgrep"
  test ! -e "$BB_HOME/receipts/bgrep.json"
  test -z "$(ls -A "$BB_HOME/staging")"

  mkdir -p "$BB_HOME/shims" "$BB_HOME/bin"
  export PATH="$BB_HOME/shims:$BB_HOME/bin:$PATH"
  assert_ok "install bgrep v1" "$BIN" install bgrep --url https://example.test/bgrep-v1 --sha256 "$(echo "$SHA_V1" | tr '[:lower:]' '[:upper:]')" --version v0.1.0
  grep -qx -- "--proto" "$CURL_LOG"
  grep -qx -- "=https" "$CURL_LOG"
  grep -qx -- "--proto-redir" "$CURL_LOG"
  grep -qx -- "--tlsv1.2" "$CURL_LOG"
  grep -qx -- "--" "$CURL_LOG"
  ! head -n1 "$CURL_LOG" | grep -q "$BB_HOME/shims"
  ! head -n1 "$CURL_LOG" | grep -q "$BB_HOME/bin"

  test -x "$BB_HOME/apps/bgrep/bgrep"
  test -L "$BB_HOME/bin/bgrep"
  test "$(file_mode "$BB_HOME/receipts/bgrep.json")" = "600"
  test -z "$(ls -A "$BB_HOME/staging")"
  test "$("$BB_HOME/bin/bgrep" hi)" = "mock-bgrep-v1:hi"

  assert_ok "idempotent reinstall" "$BIN" install bgrep --url https://example.test/bgrep-v1 --sha256 "$SHA_V1"
  assert_fail "refuse overwrite without --force" "$BIN" install bgrep --url https://example.test/bgrep-v2 --sha256 "$SHA_V2"
  assert_ok "upgrade with --force" "$BIN" install bgrep --url https://example.test/bgrep-v2 --sha256 "$SHA_V2" --version v0.2.0 --force
  test "$("$BB_HOME/bin/bgrep" ok)" = "mock-bgrep-v2:ok"

  assert_ok "install blood-bank-tools" "$BIN" install blood-bank-tools --url https://example.test/tools --sha256 "$SHA_TOOLS"
}
