#!/usr/bin/env bash
set -euo pipefail

echo "🤖 Pulling Ollama models for Ghost-Coder..."

if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama is not installed. Please install it first: brew install ollama"
    exit 1
fi

echo "Pulling deepseek-coder-v2 (Reasoning)..."
ollama pull deepseek-coder-v2

echo "Pulling moondream (Vision)..."
ollama pull moondream

echo "✅ Models ready."
