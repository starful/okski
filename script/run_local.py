#!/usr/bin/env python3
"""로컬 미리보기를 8080에 띄운다. 지도 키는 Secret Manager에서 읽어 환경 변수로만 넘기고 파일에 쓰지 않는다."""
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
key = subprocess.run(["gcloud", "secrets", "versions", "access", "latest", "--secret=JPFUN_GOOGLE_MAPS_API_KEY",
                      "--project=starful-258005"], capture_output=True, text=True, check=True).stdout.strip()
(ROOT / "tmp").mkdir(exist_ok=True)
with open(ROOT / "tmp/server.log", "a") as log:
    p = subprocess.Popen([".venv/bin/gunicorn", "--bind", "127.0.0.1:8080", "--threads", "4", "app:app"], cwd=ROOT,
                         env={**os.environ, "GOOGLE_MAPS_API_KEY": key}, stdin=subprocess.DEVNULL, stdout=log,
                         stderr=subprocess.STDOUT, start_new_session=True)
print(p.pid)
