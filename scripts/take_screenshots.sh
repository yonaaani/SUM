#!/bin/bash
CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"
OUT="D:/yonaaani/Course-work/data/screenshots"

declare -A SITES=(
  [github]="https://github.com"
  [youtube]="https://www.youtube.com"
  [wikipedia]="https://www.wikipedia.org"
  [apple]="https://www.apple.com"
  [microsoft]="https://www.microsoft.com"
  [netflix]="https://www.netflix.com"
  [spotify]="https://www.spotify.com"
  [airbnb]="https://www.airbnb.com"
  [booking]="https://www.booking.com"
  [medium]="https://medium.com"
  [stackoverflow]="https://stackoverflow.com"
  [ebay]="https://www.ebay.com"
  [nytimes]="https://www.nytimes.com"
  [bbc]="https://www.bbc.com"
  [notion]="https://www.notion.so"
  [figma]="https://www.figma.com"
  [discord]="https://discord.com"
  [dropbox]="https://www.dropbox.com"
  [tesla]="https://www.tesla.com"
  [pinterest]="https://www.pinterest.com"
)

for name in "${!SITES[@]}"; do
  url="${SITES[$name]}"
  echo "[*] $name <- $url"
  "$CHROME" --headless --disable-gpu --no-sandbox --hide-scrollbars \
    --window-size=1280,800 --virtual-time-budget=8000 \
    --screenshot="$OUT/$name.png" "$url" 2>/dev/null
done

echo "[+] Done"
ls -la "$OUT"
