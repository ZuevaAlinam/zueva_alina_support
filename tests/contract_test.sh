#!/bin/bash
URL="http://localhost:8000"
COOKIE_USER="/tmp/test_cookies_user.txt"
COOKIE_SUPPORT="/tmp/test_cookies_support.txt"

echo "=== ТЕСТИРОВАНИЕ КОНТРАКТА ==="

# 1. Логин обычным пользователем (user500, роль user)
curl -s -c $COOKIE_USER -X POST $URL/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"user500","password":"demo"}' > /dev/null

# 2. Создание заявки
CREATE_RESP=$(curl -s -b $COOKIE_USER -X POST $URL/api/tickets \
  -H 'Content-Type: application/json' \
  -d '{"title":"contract test","body":"test","category_id":6}')

TICKET_ID=$(echo "$CREATE_RESP" | python3 -c "import sys, json; print(json.load(sys.stdin).get('id', ''))" 2>/dev/null)
STATUS=$(echo "$CREATE_RESP" | python3 -c "import sys, json; print(json.load(sys.stdin).get('status', ''))" 2>/dev/null)

if [ -n "$TICKET_ID" ] && [ "$STATUS" == "new" ]; then
  echo "PASS: Создание заявки (id=$TICKET_ID, status=new)"
else
  echo "FAIL: Создание заявки. Ответ: $CREATE_RESP"
  exit 1
fi

# 3. Смена статуса обычным пользователем (должно быть 403)
PATCH_USER=$(curl -s -o /dev/null -w "%{http_code}" -b $COOKIE_USER -X PATCH $URL/api/tickets/$TICKET_ID/status \
  -H 'Content-Type: application/json' \
  -d '{"status":"in_progress"}')

if [ "$PATCH_USER" == "403" ]; then
  echo "PASS: Смена статуса обычным пользователем запрещена (403)"
else
  echo "FAIL: Смена статуса обычным пользователем вернула код $PATCH_USER (ожидался 403)"
fi

# 4. Логин саппортом (user0, роль support)
curl -s -c $COOKIE_SUPPORT -X POST $URL/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"user0","password":"demo"}' > /dev/null

# 5. Смена статуса саппортом (должно быть 200)
PATCH_SUP=$(curl -s -o /dev/null -w "%{http_code}" -b $COOKIE_SUPPORT -X PATCH $URL/api/tickets/$TICKET_ID/status \
  -H 'Content-Type: application/json' \
  -d '{"status":"in_progress"}')

if [ "$PATCH_SUP" == "200" ]; then
  echo "PASS: Смена статуса саппортом (200)"
else
  echo "FAIL: Смена статуса саппортом вернула код $PATCH_SUP (ожидался 200)"
fi

# 6. Добавление комментария саппортом (должно быть 201)
COMMENT_RESP=$(curl -s -o /dev/null -w "%{http_code}" -b $COOKIE_SUPPORT -X POST $URL/api/tickets/$TICKET_ID/comments \
  -H 'Content-Type: application/json' \
  -d '{"body":"Тестовый ответ"}')

if [ "$COMMENT_RESP" == "201" ]; then
  echo "PASS: Добавление комментария (201)"
else
  echo "FAIL: Добавление комментария вернуло код $COMMENT_RESP"
fi

echo "=== ТЕСТИРОВАНИЕ ЗАВЕРШЕНО ==="
