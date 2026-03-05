#!/usr/bin/env bash
set -euo pipefail

echo "Creating virtual environment .venv (if missing)..."
python3 -m venv .venv

echo "Activating virtualenv and installing requirements..."
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

if [ ! -f .env ]; then
  echo "Copying .env.example to .env"
  cp .env.example .env
fi

echo "Initializing database..."
python main.py init-db

echo "Ensuring admin user exists..."
python create_admin.py

echo "Starting Flask development server..."
python main.py
