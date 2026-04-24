#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://127.0.0.1:8000}"

echo "== normal_single =="
curl -sS -X POST "$BASE_URL/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "auto",
    "count": 2,
    "prompt": "basic generation"
  }'
echo
echo

echo "== front_back_split success =="
curl -sS -X POST "$BASE_URL/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "auto",
    "count": 1,
    "front_asset_url": "https://example.com/front.png",
    "back_asset_url": "https://example.com/back.png"
  }'
echo
echo

echo "== front_back_split fail-fast (front fails) =="
curl -sS -X POST "$BASE_URL/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "auto",
    "count": 1,
    "front_asset_url": "https://example.com/front.png",
    "back_asset_url": "https://example.com/back.png",
    "simulate": { "fail_steps": ["front"] }
  }'
echo
echo

echo "== model_bg_single_step =="
curl -sS -X POST "$BASE_URL/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "auto",
    "count": 2,
    "model_asset_url": "https://example.com/model.png",
    "background_asset_url": "https://example.com/background.png"
  }'
echo
echo

echo "== invalid request =="
curl -sS -X POST "$BASE_URL/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "front_back_split",
    "count": 1,
    "front_asset_url": "https://example.com/front-only.png"
  }'
echo

