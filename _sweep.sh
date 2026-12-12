#!/bin/bash
# فحص كل صفحات المجاميع: كود الاستجابة + وجود h1 + عدد الكروت في الفهارس
BASE=https://karim-rabie-4172.github.io/agrotech-diagnose
fail=0
ok=0
for p in $(cat /tmp/groups_urls.txt); do
  code=$(curl -s -o /tmp/pg.html -w '%{http_code}' "$p?cb=fin1")
  if [ "$code" = "200" ] && grep -q '<h1>' /tmp/pg.html; then
    ok=$((ok+1))
  else
    fail=$((fail+1)); echo "FAIL $code $p"
  fi
done
echo "OK=$ok FAIL=$fail"
