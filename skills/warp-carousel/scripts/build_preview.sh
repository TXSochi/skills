#!/usr/bin/env bash
# Build a single self-contained HTML preview of the Warp Carousel (React + Inter font inlined).
# Usage: build_preview.sh <out.html> [cards.json] [background] [credit]
#   cards.json  optional JSON array of WarpCard objects (see SKILL.md); omit for the default four cards
#   background  optional stage colour, default #efefef
#   credit      optional footer text, default "© Michael C"; pass "" for none
set -euo pipefail
OUT="$(realpath -m "${1:?usage: build_preview.sh <out.html> [cards.json] [background] [credit]}")"
CARDS="${2:-}"
BG="${3:-#efefef}"
CREDIT="${4-© Michael C}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

cd "$WORK"
npm init -y >/dev/null
npm i --silent react@19 react-dom@19 @fontsource/inter esbuild@0.25 >/dev/null
cp "$HERE/assets/warp-carousel.tsx" ./warp-carousel.tsx
if [ -n "$CARDS" ]; then cp "$(realpath "$CARDS")" ./cards.json; else echo 'null' > ./cards.json; fi
printf '%s' "$BG" > ./bg.txt
printf '%s' "$CREDIT" > ./credit.txt

cat > entry.tsx <<'EOF'
import * as React from "react";
import { createRoot } from "react-dom/client";
import "@fontsource/inter/latin-300.css";
import "@fontsource/inter/latin-400.css";
import "@fontsource/inter/latin-500.css";
import { WarpCarousel, type WarpCard } from "./warp-carousel";
import cardsJson from "./cards.json";
import bg from "./bg.txt";
import credit from "./credit.txt";

const cards = (cardsJson as WarpCard[] | null) ?? undefined;
function App() {
  return (
    <main style={{ position: "relative", height: "100vh", minHeight: 340, width: "100%", overflow: "hidden", background: bg }}>
      <WarpCarousel cards={cards} background={bg} style={{ width: "100%", height: "100%" }} />
      {credit ? <footer className="credit">{credit}</footer> : null}
    </main>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
EOF

npx esbuild entry.tsx --bundle --minify --format=iife --jsx=automatic \
  --define:process.env.NODE_ENV='"production"' \
  --loader:.woff2=dataurl --loader:.woff=empty --loader:.txt=text \
  --outdir=out --log-level=warning

python3 -I - "$OUT" "$BG" <<'EOF'
import sys
out, bg = sys.argv[1], sys.argv[2]
js = open('out/entry.js').read().replace('</script', '<\\/script')
css = open('out/entry.css').read()
html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Warp Carousel</title>
<style>
{css}
html,body{{margin:0;height:100%;background:{bg}}}
.credit{{pointer-events:none;position:absolute;left:0;right:0;bottom:0;display:flex;justify-content:center;padding-bottom:16px;font:400 12px/1 Inter,system-ui,sans-serif;letter-spacing:.02em;color:#737373}}
</style>
</head>
<body>
<div id="root"></div>
<script>{js}</script>
</body>
</html>
'''
open(out, 'w').write(html)
print(f"wrote {out} ({len(html)//1024} KB)")
EOF
