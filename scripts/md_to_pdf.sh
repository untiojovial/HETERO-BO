#!/usr/bin/env bash
# Render Markdown to PDF: pandoc -> standalone HTML (MathML) -> preinstalled Chromium via Node Playwright.
# Usage: scripts/md_to_pdf.sh in.md out.pdf
set -euo pipefail
in="$1"; out="$2"
tmp="$(mktemp -d)"
pandoc "$in" -s --mathml -o "$tmp/doc.html" --metadata lang=es
sed -i 's|</head>|<style>body{font-family:serif;max-width:46em;margin:2em auto;line-height:1.45} table{border-collapse:collapse} td,th{border:1px solid gray;padding:2px 6px}</style></head>|' "$tmp/doc.html"
node -e "
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://$tmp/doc.html');
await p.pdf({path:'$(realpath -m "$out")',format:'A4',margin:{top:'2cm',bottom:'2cm',left:'2cm',right:'2cm'}});
await b.close();})();"
rm -rf "$tmp"
echo "wrote $out"
