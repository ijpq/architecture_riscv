#!/usr/bin/env bash
# Regenerate SVG/HTML, then PNG and PDF with headless Chrome.
set -euo pipefail
cd "$(dirname "$0")"
python3 draw.py
url="file://$PWD/03-five-stage-code-map.html"
google-chrome --headless --disable-gpu --no-sandbox --hide-scrollbars --window-size=3100,1720 \
  --screenshot="$PWD/03-five-stage-code-map.png" "$url"
google-chrome --headless --disable-gpu --no-sandbox --no-pdf-header-footer \
  --print-to-pdf="$PWD/03-five-stage-code-map.pdf" "$url"
