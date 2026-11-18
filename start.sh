#!/usr/bin/env bash
# Starts HireHub (8001) and Speak-to-Apply (8002). Works in GitHub Codespaces and on Linux/Mac.
cd "$(dirname "$0")" || exit 1

# Keys: Codespaces secrets arrive as environment variables; locally, fall back to ../hirehub-keys/keys.env
if [ -z "$GROQ_API_KEY" ] && [ -f ../hirehub-keys/keys.env ]; then set -a; . ../hirehub-keys/keys.env; set +a; fi
if [ -z "$GROQ_API_KEY" ]; then
  echo "No GROQ_API_KEY found: running with sample AI output (MOCK mode)."
  echo "Add it at github.com/settings/codespaces (Secrets) and restart the codespace for the real thing."
  export MOCK_LLM=1
fi

export PREFILL_SECRET="${PREFILL_SECRET:-$(python3 -c 'import secrets;print(secrets.token_urlsafe(24))')}"
export RECRUITER_PASSWORD="${RECRUITER_PASSWORD:-hirehub-demo}"
export HIREHUB_URL="http://localhost:8001"

if [ -n "$CODESPACE_NAME" ]; then
  DOMAIN="${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
  export HIREHUB_PUBLIC_URL="https://${CODESPACE_NAME}-8001.${DOMAIN}"
  SPEAK_PUBLIC_URL="https://${CODESPACE_NAME}-8002.${DOMAIN}"
  # make both links work for anyone you share them with (not just you)
  gh codespace ports visibility 8001:public 8002:public -c "$CODESPACE_NAME" >/dev/null 2>&1 \
    || echo "Tip: in the PORTS tab, right-click ports 8001 and 8002 > Port Visibility > Public, so others can open the links."
else
  export HIREHUB_PUBLIC_URL="$HIREHUB_URL"; SPEAK_PUBLIC_URL="http://localhost:8002"
fi

# stop a previous run, if any
pkill -f "uvicorn app:app --port 800" 2>/dev/null; sleep 1
mkdir -p logs
(cd hirehub && DATA_DIR="$PWD/data" nohup python3 -m uvicorn app:app --port 8001 --host 0.0.0.0 --proxy-headers --forwarded-allow-ips "*" < /dev/null > ../logs/hirehub.log 2>&1 &)
(cd speak && DATA_DIR="$PWD/data" nohup python3 -m uvicorn app:app --port 8002 --host 0.0.0.0 --proxy-headers --forwarded-allow-ips "*" < /dev/null > ../logs/speak.log 2>&1 &)
for i in $(seq 1 30); do curl -s localhost:8002/healthz >/dev/null && curl -s localhost:8001/healthz >/dev/null && break; sleep 1; done

echo ""
echo "  Speak-to-Apply:  $SPEAK_PUBLIC_URL"
echo "  HireHub:         $HIREHUB_PUBLIC_URL"
echo "  Recruiter view:  $HIREHUB_PUBLIC_URL/recruiter   (user: recruiter, password: $RECRUITER_PASSWORD)"
echo "  Metrics:         $SPEAK_PUBLIC_URL/stats"
echo "  Logs:            logs/"
