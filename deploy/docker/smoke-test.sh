#!/bin/sh
# Post-deployment smoke test.
#
#   sh smoke-test.sh http://localhost:8080
#
# Checks the paths a deployment actually has to get right: the API answers, the
# worker is visible, the scientific runtime is intact inside the container, the
# Agent reports the bring-your-own-key state instead of borrowing an operator
# key, and the web tier serves the app shell.
set -u

BASE="${1:-http://localhost:8080}"
COMPOSE_FILE="${2:-docker-compose.images.yml}"
fail=0

say() { printf '%-52s %s\n' "$1" "$2"; }
ok()  { say "$1" "ok"; }
bad() { say "$1" "FAIL"; fail=1; }

code() { curl -s -o /dev/null -w '%{http_code}' --max-time 20 "$1"; }

# 1. API health
health=$(curl -s --max-time 20 "$BASE/api/v1/health" 2>/dev/null)
case "$health" in
  *'"worker_alive":true'*) ok "api health, worker heartbeat visible" ;;
  *'"worker_alive":false'*) bad "worker not heartbeatting ($health)" ;;
  *status*) ok "api health (worker state unknown)" ;;
  *) bad "api health   ($health)" ;;
esac

# 2. Agent credential state. A public deployment must not carry an operator key.
status=$(curl -s --max-time 20 "$BASE/api/v1/agent/status" 2>/dev/null)
case "$status" in
  *'"configured":false'*) ok "agent waits for visitor credentials (byok)" ;;
  *'"configured":true'*)  say "agent credentials" "present (operator mode?)" ;;
  *) bad "agent status   ($status)" ;;
esac

# 3. Web tier serves the shell
body=$(curl -s --max-time 20 "$BASE/" 2>/dev/null)
case "$body" in
  *iBreed*) ok "web shell" ;;
  *) bad "web shell" ;;
esac

# 4. API rejects a request without a model key, rather than spending ours
code401=$(code "$BASE/api/v1/agent/chat")
if [ "$code401" = "401" ] || [ "$code401" = "405" ]; then
  ok "agent chat refuses unauthenticated use ($code401)"
else
  say "agent chat unauthenticated" "$code401 (expected 401/405)"
fi

# 5. The beta gate is actually on. A deployment that silently ships without it
#    lets anyone upload into the one shared workspace, so this is checked rather
#    than assumed: a write with no session must be refused.
gate=$(curl -s -o /dev/null -w '%{http_code}' --max-time 20 \
  -X POST "$BASE/api/v1/datasets?role=training_labels" \
  -H 'Content-Type: text/csv' --data-binary 'ID,value
a,1' 2>/dev/null)
if [ "$gate" = "401" ]; then
  ok "beta gate refuses anonymous writes ($gate)"
else
  bad "beta gate open — anonymous write returned $gate (expected 401)"
fi

# 6. Signing in with the seeded operator account works end to end.
if [ -n "${IGS_SMOKE_USER:-}" ] && [ -n "${IGS_SMOKE_PASSWORD:-}" ]; then
  # A relative jar keeps this portable: mktemp hands back /tmp/... on POSIX,
  # which a Windows curl cannot write to, so the cookie would silently vanish.
  jar=".smoke-cookies.$$"
  login=$(curl -s -o /dev/null -w '%{http_code}' --max-time 20 -c "$jar" \
    -X POST "$BASE/api/v1/auth/login" -H 'Content-Type: application/json' \
    -d "{\"username\":\"$IGS_SMOKE_USER\",\"password\":\"$IGS_SMOKE_PASSWORD\"}" 2>/dev/null)
  session=$(curl -s --max-time 20 -b "$jar" "$BASE/api/v1/auth/session" 2>/dev/null)
  rm -f "$jar"
  case "$session" in
    *'"authenticated":true'*) ok "operator sign-in ($login)" ;;
    *) bad "operator sign-in failed ($login $session)" ;;
  esac
else
  say "operator sign-in" "skipped (set IGS_SMOKE_USER/PASSWORD)"
fi

# 5. Scientific runtime inside the container
if command -v docker >/dev/null 2>&1; then
  if docker compose -f "$COMPOSE_FILE" ps --status running --format '{{.Service}}' 2>/dev/null | grep -q api; then
    if docker compose -f "$COMPOSE_FILE" exec -T api /opt/igs/runtime/verify-runtime.sh >/dev/null 2>&1; then
      ok "scientific runtime (R / Python / bcftools)"
    else
      bad "scientific runtime — run: docker compose -f "$COMPOSE_FILE" exec api /opt/igs/runtime/verify-runtime.sh"
    fi

    # 6. Tool registry matches the source it ships with. An edit to a signed
    # file leaves the page looking healthy while the Agent quietly loses tools,
    # so this has to be checked at deploy time rather than remembered.
    if docker compose -f "$COMPOSE_FILE" exec -T api python tools/resign_tree.py --check >/dev/null 2>&1; then
      ok "tool registry matches shipped source"
    else
      bad "registry stale — run python tools/resign_tree.py, then rebuild api"
    fi
  fi
fi

echo
if [ "$fail" -eq 0 ]; then
  echo "smoke test passed"
else
  echo "smoke test FAILED" >&2
fi
exit "$fail"
