#!/usr/bin/env bash
# Rebuild the Meta Quest / SideQuest app for Nia's Number Garden World.
#
# You only need a new build when the APP itself changes (name, icon, version for the store).
# Game changes pushed to this repo show up in the app automatically, because the app opens
# the live site: https://mrimagemakers.github.io/NiasVRWorld/
#
# Needs: Node 18+, JDK 17, Android SDK (build-tools 34, platform 34), and the signing key
# android.keystore (NOT in this repo — keep it private; every update must use the same key).
#
#   npm install --global @meta-quest/bubblewrap-cli
#   export JAVA_HOME=/path/to/jdk-17 ANDROID_HOME=/path/to/android-sdk
#   export BUBBLEWRAP_KEYSTORE_PASSWORD=...  BUBBLEWRAP_KEY_PASSWORD=...   (same password)
#   cp /safe/place/android.keystore quest/android/
#   bash quest/build.sh
#
# For a store update, first raise appVersionCode (1 → 2 …) and appVersion in
# quest/android/twa-manifest.json.
set -euo pipefail
cd "$(dirname "$0")/android"
[ -f android.keystore ] || { echo "Put android.keystore in quest/android/ first."; exit 1; }
bubblewrap update --skipVersionUpgrade
# Meta Horizon Store requirements (bubblewrap's template still says 32 / jcenter)
sed -i.bak 's/jcenter()/mavenCentral()/' build.gradle
sed -i.bak 's/compileSdkVersion [0-9]*/compileSdkVersion 34/; s/^\(\s*\)targetSdkVersion [0-9]*/\1\/\/noinspection ExpiredTargetSdkVersion\n\1targetSdkVersion 34/' app/build.gradle
# Bubblewrap regenerates the manifest; enforce backup protection after update.
sed -i.bak 's/android:allowBackup="true"/android:allowBackup="false"/' app/src/main/AndroidManifest.xml
grep -q 'android:allowBackup="false"' app/src/main/AndroidManifest.xml
rm -f build.gradle.bak app/build.gradle.bak app/src/main/AndroidManifest.xml.bak
bubblewrap build --skipPwaValidation
V=$(node -p "require('./twa-manifest.json').appVersion")
mkdir -p ../releases
cp app-release-signed.apk "../releases/NiasNumberGardenWorld-$V.apk"
cp app-release-bundle.aab "../releases/NiasNumberGardenWorld-$V.aab"
echo "Built quest/releases/NiasNumberGardenWorld-$V.apk"
