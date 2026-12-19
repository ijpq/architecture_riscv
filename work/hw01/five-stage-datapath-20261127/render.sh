#!/usr/bin/env bash
# Regenerate SVG/HTML, then PNG and PDF with headless Chrome.
set -euo pipefail
cd "$(dirname "$0")"
python3 draw.py
url="file://$PWD/01-five-stage-datapath-v2.html"
google-chrome --headless --disable-gpu --no-sandbox --hide-scrollbars --window-size=2300,1310 \
  --screenshot="$PWD/01-five-stage-datapath-v2.png" "$url"
google-chrome --headless --disable-gpu --no-sandbox --no-pdf-header-footer \
  --print-to-pdf="$PWD/01-five-stage-datapath-v2.pdf" "$url"
