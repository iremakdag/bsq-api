#!/usr/bin/env bash
set -u

cd "$(dirname "$0")/.."

URL="${URL:-http://localhost:8000}"
NORMAL_SECONDS="${NORMAL_SECONDS:-240}"
ERROR_SECONDS="${ERROR_SECONDS:-240}"

curl -s "$URL/generate?lines=600&cols=600&seed=1" > /tmp/bsq_slow.map
curl -s "$URL/generate?lines=800&cols=800&seed=1" > /tmp/bsq_timeout.map

send() {
  curl -s -o /dev/null -w "%{http_code} " "$@"
}

normal_round() {
  send -X POST "$URL/solve" --data-binary @maps/example.map
  curl -s "$URL/generate?lines=150&cols=150" | send -X POST "$URL/solve" --data-binary @-
  send -X POST "$URL/solve" --data-binary 'bozuk'
  send "$URL/yok"
}

echo "phase 1: normal traffic with slow requests for ${NORMAL_SECONDS}s"
round=0
end=$((SECONDS + NORMAL_SECONDS))
while [ "$SECONDS" -lt "$end" ]; do
  round=$((round + 1))
  printf "round %d: " "$round"
  normal_round
  if [ $((round % 3)) -eq 0 ]; then
    send -X POST "$URL/solve" --data-binary @/tmp/bsq_slow.map
  fi
  echo
  sleep 1
done

echo "phase 2: same traffic plus timeouts for ${ERROR_SECONDS}s"
end=$((SECONDS + ERROR_SECONDS))
while [ "$SECONDS" -lt "$end" ]; do
  round=$((round + 1))
  printf "round %d: " "$round"
  normal_round
  if [ $((round % 3)) -eq 0 ]; then
    send -X POST "$URL/solve" --data-binary @/tmp/bsq_slow.map
  fi
  send -X POST "$URL/solve" --data-binary @/tmp/bsq_timeout.map
  echo
  sleep 1
done

echo "done"