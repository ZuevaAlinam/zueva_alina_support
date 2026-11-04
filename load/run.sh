#!/bin/bash
# Пример запуска: BASE_URL=http://localhost:8000 ./run.sh
# Ступени: 1, 2, 4, 8, 16, 32 RPS по 30 секунд

RATES=(1 2 4 8 16 32)
DURATION=30s
BASE=${BASE_URL:-http://localhost:8000}

for r in "${RATES[@]}"; do
  echo "=== Mixed profile: RATE=$r ==="
  k6 run -e BASE_URL=$BASE -e RATE=$r -e DURATION=$DURATION load/mixed.js
  sleep 5
done

for r in "${RATES[@]}"; do
  echo "=== Heavy operation (summary): RATE=$r ==="
  k6 run -e BASE_URL=$BASE -e RATE=$r -e DURATION=$DURATION load/heavy.js
  sleep 5
done