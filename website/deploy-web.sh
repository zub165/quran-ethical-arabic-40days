#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APP="$ROOT/app"
SITE="$ROOT/website"
SLUG="quran-ethical-arabic-40days"
OUT="${TMPDIR:-/tmp}/quran40-pages"
VERSION="$(awk '/^version:/{print $2}' "$APP/pubspec.yaml" | cut -d+ -f1)"

cd "$APP"
flutter build web --release --base-href "/${SLUG}/app/"

rm -rf "$OUT"
mkdir -p "$OUT/app"
cp "$SITE/index.html" "$SITE/privacy.html" "$SITE/support.html" "$SITE/delete.html" \
  "$SITE/pay.html" "$SITE/paypal-config.js" "$SITE/favicon.png" "$SITE/.nojekyll" "$OUT/"
if [[ -f "$SITE/logo.png" ]]; then cp "$SITE/logo.png" "$OUT/"; fi
if [[ -f "$SITE/flyer.html" ]]; then cp "$SITE/flyer.html" "$OUT/"; fi
if [[ -f "$SITE/flyer.jpg" ]]; then cp "$SITE/flyer.jpg" "$OUT/"; fi
cp -R "$APP/build/web/." "$OUT/app/"

echo "Built gated web $VERSION into $OUT"
echo "GitHub Pages for this repo is published by .github/workflows/deploy-web.yml on push to master."
