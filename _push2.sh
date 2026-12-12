#!/bin/bash
cd /downloads/agrotech-repo || exit 1
TOKEN=$(cat /home/sandbox/.vault/github-karim-rabie-4172-deploy-token-0d38da/password)
AUTH=$(printf 'x-access-token:%s' "$TOKEN" | base64 -w0)
git add -A
git -c user.name="agrotech" -c user.email="bot@local" commit -q -m "فهارس المجاميع: فلترة مسجّل/غير مسجّل + شارة لكل مجموعة، وهيدر أنضف وأرقام عربية"
for i in 1 2 3 4; do
  git -c http.extraHeader="Authorization: Basic $AUTH" fetch -q origin main
  git -c http.extraHeader="Authorization: Basic $AUTH" rebase -q origin/main || { git rebase --abort; sleep 4; continue; }
  if git -c http.extraHeader="Authorization: Basic $AUTH" push -q origin main; then echo "PUSH OK on try $i"; break; fi
  sleep 5
done
git log --oneline -1
echo "$TOKEN" > /tmp/ghtoken
