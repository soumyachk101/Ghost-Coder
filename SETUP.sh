#!/usr/bin/env bash
set -euo pipefail

echo "🔧 Setting up Ghost-Coder..."

# 1. Setup Directories
bash ./scripts/setup_dirs.sh

# 2. Install Python dependencies
echo "🐍 Installing Python dependencies..."
cd backend
python3 -m pip install --upgrade pip wheel "setuptools<82"
python3 -m pip install numpy==1.26.4
python3 -m pip install -r requirements.txt
cd ..

# 3. Install Node.js dependencies (Next.js frontend)
echo "📦 Installing Node.js dependencies..."
cd frontend
npm install
cd ..

# 3. Pull Ollama models
bash ./scripts/install_models.sh

# 4. Add Zsh hook
echo "🐚 Adding Zsh hook to ~/.zshrc..."
HOOK_FILE="$(pwd)/zsh/ghost_logger.zsh"
if ! grep -q "Ghost-Coder Logger" ~/.zshrc; then
    echo "" >> ~/.zshrc
    echo "source \"$HOOK_FILE\"" >> ~/.zshrc
    echo "✅ Added 'source \"$HOOK_FILE\"' to ~/.zshrc"
else
    echo "ℹ️ Zsh hook already present in ~/.zshrc"
fi

echo "✅ Ghost-Coder setup complete!"
echo "To start the system, run:"
echo "  1. (Backend) cd backend && python3 main.py"
echo "  2. (Frontend) cd frontend && npm run dev"
