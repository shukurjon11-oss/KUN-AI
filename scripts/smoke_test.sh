#!/usr/bin/env bash
# Kun AI API smoke testi (lokal server talab qilinadi: 127.0.0.1:8000)
BASE="http://127.0.0.1:8000/api"
PY="backend/.venv/Scripts/python.exe"
pass=0
fail=0

check() {
  local label="$1" expected="$2" actual="$3"
  if [ "$actual" = "$expected" ]; then
    echo "OK   $label ($actual)"
    pass=$((pass + 1))
  else
    echo "FAIL $label (kutilgan $expected, olindi $actual)"
    fail=$((fail + 1))
  fi
}

login=$(curl -s -X POST "$BASE/accounts/auth/dev-login/" -H "Content-Type: application/json" -d '{}')
TOKEN=$(echo "$login" | "$PY" -c "import sys,json;print(json.load(sys.stdin)['access'])" 2>/dev/null)
AUTH="Authorization: Bearer $TOKEN"
echo "Token olindi: ${TOKEN:0:12}..."

code=$(curl -s -o /dev/null -w "%{http_code}" -H "$AUTH" "$BASE/reports/dashboard/")
check "Bosh sahifa" 200 "$code"

onboard=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE/accounts/onboarding/" \
  -H "$AUTH" -H "Content-Type: application/json" \
  -d '{"first_name":"Shukurjon","last_name":"Abdulhakimov","age":25,"gender":"male","height_cm":180,"current_weight_kg":82,"target_weight_kg":75,"activity_level":"moderate","goal":"lose"}')
check "Onboarding" 200 "$onboard"

targets=$(curl -s -H "$AUTH" "$BASE/nutrition/targets/" | "$PY" -c "import sys,json;d=json.load(sys.stdin);print(d['targets']['calories'])")
echo "Kunlik kaloriya maqsadi: $targets kcal"

foods=$(curl -s -H "$AUTH" "$BASE/meals/foods/?q=osh")
food_id=$(echo "$foods" | "$PY" -c "import sys,json;print(json.load(sys.stdin)['foods'][0]['id'])" 2>/dev/null)
echo "Bazadan topildi: osh (id=$food_id)"

code=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE/meals/entries/" \
  -H "$AUTH" -H "Content-Type: application/json" \
  -d "{\"food_id\":$food_id,\"portion_grams\":250,\"meal_type\":\"lunch\"}")
check "Qo'lda ovqat qo'shish" 201 "$code"

meals_total=$(curl -s -H "$AUTH" "$BASE/meals/today/" | "$PY" -c "import sys,json;print(json.load(sys.stdin)['summary']['totals']['calories'])")
echo "Bugungi kaloriya: $meals_total kcal"

code=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE/hydration/logs/" \
  -H "$AUTH" -H "Content-Type: application/json" -d '{"amount_ml":250}')
check "Suv qo'shish" 201 "$code"

water=$(curl -s -H "$AUTH" "$BASE/hydration/today/" | "$PY" -c "import sys,json;d=json.load(sys.stdin);print(str(d['total_ml'])+'/'+str(d['goal_ml']))")
echo "Bugungi suv: $water ml"

code=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE/meals/analyze/" -H "$AUTH")
check "Rasmsiz tahlil rad etiladi" 400 "$code"

code=$(curl -s -o /dev/null -w "%{http_code}" -H "$AUTH" "$BASE/reports/weekly/")
check "Free uchun haftalik yopiq" 403 "$code"

checkout=$(curl -s -X POST "$BASE/subscriptions/checkout/" -H "$AUTH" \
  -H "Content-Type: application/json" -d '{"plan_code":"pro","period":"month"}')
status=$(echo "$checkout" | "$PY" -c "import sys,json;print(json.load(sys.stdin)['payment']['status'])" 2>/dev/null)
check "Sinov to'lovi" paid "$status"

code=$(curl -s -o /dev/null -w "%{http_code}" -H "$AUTH" "$BASE/reports/weekly/")
check "PRO uchun haftalik ochiq" 200 "$code"

plan=$(curl -s -H "$AUTH" "$BASE/subscriptions/me/" | "$PY" -c "import sys,json;print(json.load(sys.stdin)['plan']['code'])")
echo "Joriy tarif: $plan"

code=$(curl -s -o /dev/null -w "%{http_code}" -H "$AUTH" "$BASE/workouts/plan/")
check "Mashq rejasi" 200 "$code"

code=$(curl -s -o /dev/null -w "%{http_code}" -H "$AUTH" "$BASE/sleep/logs/")
check "Uyqu statistikasi" 200 "$code"

code=$(curl -s -o /dev/null -w "%{http_code}" -H "$AUTH" "$BASE/ai/status/")
check "AI holati" 200 "$code"

echo "-----"
echo "Natija: $pass o'tdi, $fail xato"
[ "$fail" = "0" ]
