#!/usr/bin/env bash
set -euo pipefail

echo "📂 Setting up Ghost-Coder directory structure..."

mkdir -p "$HOME/.ghost_coder/chroma"
mkdir -p "$HOME/.ghost_logs/screenshots"
mkdir -p "$HOME/.ghost_logs/audio"
mkdir -p "$HOME/.ghost_logs/queue/pending"
mkdir -p "$HOME/.ghost_logs/queue/processing"
mkdir -p "$HOME/.ghost_logs/queue/failed"

chmod 700 "$HOME/.ghost_coder"
chmod 700 "$HOME/.ghost_logs"

echo "✅ Directories created at ~/.ghost_coder and ~/.ghost_logs"
