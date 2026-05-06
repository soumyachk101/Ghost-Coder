#!/usr/bin/env bash
set -euo pipefail

echo "🗑  Ghost-Coder data wipe"
read -r -p "Delete ALL memories, screenshots, audio, and ChromaDB? [y/N] " ans
case "$ans" in
  y|Y|yes|YES) ;;
  *) echo "Aborted."; exit 0 ;;
esac

# Try API purge first if backend is up
if curl -fsS -X DELETE "http://localhost:8000/settings/purge" >/dev/null 2>&1; then
  echo "✅ ChromaDB + BM25 purged via API."
else
  echo "⚠ Backend offline — wiping disk directly."
  rm -rf "$HOME/.ghost_coder/chroma" "$HOME/.ghost_coder/bm25_index.pkl"
fi

rm -rf "$HOME/.ghost_logs/screenshots" "$HOME/.ghost_logs/audio" "$HOME/.ghost_logs/queue"
rm -f  "$HOME/.ghost_logs/session.log"

mkdir -p "$HOME/.ghost_logs/screenshots" "$HOME/.ghost_logs/audio" \
         "$HOME/.ghost_logs/queue/pending" "$HOME/.ghost_logs/queue/processing" \
         "$HOME/.ghost_logs/queue/failed"
chmod 700 "$HOME/.ghost_logs"

echo "✅ Wipe complete."
