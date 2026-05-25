# ─── Ghost-Coder Logger ────────────────────────────────────────────
# Resolve repo root (directory containing this file's parent)
GHOST_REPO_DIR="${GHOST_REPO_DIR:-$(cd "$(dirname "${(%):-%x}")/.." 2>/dev/null && pwd)}"
GHOST_LOG_DIR="$GHOST_REPO_DIR/.ghost_data/logs"
GHOST_LOG_FILE="$GHOST_LOG_DIR/session.log"
GHOST_SESSION_ID=$(uuidgen | tr '[:upper:]' '[:lower:]' | cut -c1-12)
GHOST_CMD_START=0

# Exclusion patterns — commands matching these are NOT logged
GHOST_EXCLUDE_PATTERNS=(
  "password" "passwd" "secret" "token" "api_key"
  "export.*KEY" "export.*SECRET" "export.*TOKEN"
  "ssh-add" "gpg" "keychain"
)

ghost_should_exclude() {
  local cmd="$1"
  for pattern in "${GHOST_EXCLUDE_PATTERNS[@]}"; do
    if echo "$cmd" | grep -qiE "$pattern"; then
      return 0  # Should exclude
    fi
  done
  return 1  # Safe to log
}

ghost_preexec() {
  GHOST_CMD_START=$EPOCHREALTIME
  GHOST_CURRENT_CMD="$1"
}

ghost_precmd() {
  local exit_code=$?
  local cmd="${GHOST_CURRENT_CMD:-}"
  [[ -z "$cmd" ]] && return

  ghost_should_exclude "$cmd" && return

  local duration_ms=$(( (EPOCHREALTIME - GHOST_CMD_START) * 1000 ))
  local timestamp=$(date -u +"%Y-%m-%dT%H:%M:%S%z")

  local entry=$(python3 -c "
import json, sys
print(json.dumps({
  'timestamp': '$timestamp',
  'command': '''$cmd''',
  'exit_code': $exit_code,
  'cwd': '$(pwd)',
  'duration_ms': ${duration_ms%.*},
  'session_id': '$GHOST_SESSION_ID',
  'shell': 'zsh',
  'host': '$(hostname -s)'
}))
")
  echo "$entry" >> "$GHOST_LOG_FILE"

  # Trigger background ingestor check
  [[ $exit_code -ne 0 ]] && ghost_trigger_error "$cmd" "$exit_code" &!
}

ghost_trigger_error() {
  local cmd="$1"
  local code="$2"
  # Read last 3 logged commands for context; pipe through python to extract safely
  local recent_cmds=""
  if [[ -f "$GHOST_LOG_FILE" ]]; then
    recent_cmds=$(tail -6 "$GHOST_LOG_FILE" 2>/dev/null | python3 -c "
import sys, json
cmds = []
for line in sys.stdin:
    try:
        d = json.loads(line.strip())
        cmds.append(d.get('command', ''))
    except Exception:
        pass
sys.stdout.write('\n'.join(cmds[-3:]))
" 2>/dev/null)
  fi
  python3 -c "
import json, sys
print(json.dumps({
  'command': sys.argv[1],
  'exit_code': int(sys.argv[2]),
  'cwd': sys.argv[3],
  'error_output': sys.argv[4],
}))" "$cmd" "$code" "$(pwd)" "$recent_cmds" | \
  curl -s -X POST "http://localhost:8000/ingest/error" \
    -H "Content-Type: application/json" \
    -d @- \
    > /dev/null 2>&1
}

# Quick audio note commands
ghost() {
  case "$1" in
    record) curl -s -X POST "http://localhost:8000/audio/start" > /dev/null && echo "🎙 Recording... (ghost stop to finish)" ;;
    stop)   curl -s -X POST "http://localhost:8000/audio/stop"  > /dev/null && echo "✅ Recording saved and queued." ;;
    search) open "http://localhost:3000" ;;
    purge)  bash "${GHOST_REPO_DIR:-$HOME/.ghost_coder}/scripts/purge.sh" ;;
    status) curl -s "http://localhost:8000/health" | python3 -m json.tool ;;
    *)      echo "Usage: ghost [record|stop|search|purge|status]" ;;
  esac
}

autoload -Uz add-zsh-hook
add-zsh-hook preexec ghost_preexec
add-zsh-hook precmd ghost_precmd
mkdir -p "$GHOST_LOG_DIR" "$GHOST_REPO_DIR/.ghost_data/screenshots" "$GHOST_REPO_DIR/.ghost_data/audio" "$GHOST_REPO_DIR/.ghost_data/queue"
# ─── End Ghost-Coder Logger ────────────────────────────────────────
