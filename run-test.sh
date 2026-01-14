#!/bin/bash
set -e

echo "=========================================="
echo "Bank Account Solution - Build and Test"
echo "=========================================="

# Backend: Install dependencies and run tests
echo ""
echo "=== Backend (Python API) ==="
echo ""

cd bank-account-api-py

echo "Installing Python dependencies..."
poetry install --quiet

echo "Running Python tests with detailed output..."
poetry run pytest tests/ -v --tb=long

cd ..

# Frontend: Install dependencies, build, and run lint
echo ""
echo "=== Frontend (React UI) ==="
echo ""

cd bank-account-ui

echo "Installing Node.js dependencies..."
npm install --silent

echo "Building TypeScript and Vite project..."
npm run build

echo "Running ESLint..."
npm run lint

cd ..

echo ""
echo "=========================================="
echo "All builds and tests completed successfully!"
echo "=========================================="
