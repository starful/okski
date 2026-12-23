#!/bin/bash
# OK Ski 배포. 테스트를 통과해야 Cloud Run에 올린다. 커밋이나 푸시는 하지 않는다.
#   ./deploy.sh --deploy-only                 테스트만
#   ./deploy.sh --deploy-only --with-deploy   테스트 후 배포
set -euo pipefail
cd "$(dirname "$0")"

DEPLOY=false
for arg in "$@"; do
  case "$arg" in
    --deploy-only) ;;
    --with-deploy) DEPLOY=true ;;
    *) echo "모르는 옵션: $arg" >&2; exit 2 ;;
  esac
done

.venv/bin/python -m pytest -q
$DEPLOY || exit 0

gcloud run deploy okski --source . --quiet \
  --project "${GCP_PROJECT_ID:-starful-258005}" --region us-central1 --allow-unauthenticated \
  --update-env-vars OKSKI_LIVE=1,STORE_BACKEND=firestore,FIRESTORE_COLLECTION=okski \
  --update-secrets GOOGLE_MAPS_API_KEY=JPFUN_GOOGLE_MAPS_API_KEY:latest,VISITLOG_SECRET=VISITLOG_SECRET:latest
