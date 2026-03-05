@echo off
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Write-Host 'Creating virtual environment .venv (if missing)...'
python -m venv .venv

Write-Host 'Installing/Upgrading pip and installing requirements...'
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

if (!(Test-Path .env)) {
    Write-Host 'Copying .env.example to .env'
    Copy-Item .env.example .env
}

Write-Host 'Initializing database (if not already)...'
.\.venv\Scripts\python.exe main.py init-db

Write-Host 'Ensuring admin user exists (interactive if needed)...'
.\.venv\Scripts\python.exe create_admin.py

Write-Host 'Starting the Flask development server...'
.\.venv\Scripts\python.exe main.py
