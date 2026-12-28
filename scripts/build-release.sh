#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APP="$ROOT/app"
VERSION="$(awk '/^version:/{print $2}' "$APP/pubspec.yaml")"
SEMVER="${VERSION%%+*}"
mkdir -p "$ROOT/releases"

cd "$APP"
flutter clean
flutter pub get
flutter test
flutter build appbundle --release
AAB="$APP/build/app/outputs/bundle/release/app-release.aab"
jarsigner -verify "$AAB" >/dev/null
if jarsigner -verify -verbose -certs "$AAB" 2>/dev/null | rg -q "Android Debug"; then
  echo "Android AAB is debug-signed" >&2
  exit 1
fi
cp "$AAB" "$ROOT/releases/quran-ethical-arabic-${SEMVER}-release.aab"

set +e
flutter build ipa --release --export-options-plist=ios/ExportOptionsAppStore.plist
IPA_STATUS=$?
set -e
IPA_SRC="$(ls -1 "$APP"/build/ios/ipa/*.ipa 2>/dev/null | head -1 || true)"
if [[ "$IPA_STATUS" -eq 0 && -n "$IPA_SRC" ]]; then
  TMP="$(mktemp -d)"
  unzip -q -o "$IPA_SRC" -d "$TMP"
  if ! codesign -dvv "$TMP/Payload/Runner.app" 2>&1 | rg -q "Apple Distribution"; then
    echo "IPA is not signed with Apple Distribution" >&2
    exit 1
  fi
  cp "$IPA_SRC" "$ROOT/releases/quran-ethical-arabic-${SEMVER}-appstore.ipa"
  echo "IPA ready"
else
  echo "IPA export did not complete (Xcode account or provisioning profile may be missing)." >&2
fi

echo "AAB: $ROOT/releases/quran-ethical-arabic-${SEMVER}-release.aab"
