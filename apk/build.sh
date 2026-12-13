#!/usr/bin/env bash
# Builds Palestra's APK: copies the web app into www/, makes the Android project with Capacitor, adds the share
# target, builds and signs it. Needs Node 24+, JDK 21 and the Android SDK (ANDROID_HOME). Run from anywhere.
# Signing: PALESTRA_KEYSTORE (base64 of a .keystore), PALESTRA_KEYSTORE_PASSWORD and PALESTRA_KEY_ALIAS (GitHub
# secrets). Without them it signs with a throwaway key (to check the build; that APK isn't released). Keep the same
# key: Android installs an update only over an app signed with the same key.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(dirname "$here")"
cd "$here"

version="$(grep -o "APP_VERSION = 'v[0-9]*'" "$root/js/views/settings.js" | grep -o '[0-9]*')"
echo "Palestra v$version"

rm -rf www && mkdir www
cp -r "$root"/index.html "$root"/manifest.webmanifest "$root"/guide-it.html "$root"/guide-en.html \
      "$root"/css "$root"/js "$root"/lib "$root"/fonts "$root"/icons "$root"/guide "$root"/img www/

npm install --no-audit --no-fund
rm -rf android
npx cap add android

# the app's own activity (share target) instead of the template's
pkgdir=android/app/src/main/java/io/github/nannolo45/palestra
mkdir -p "$pkgdir"
find android/app/src/main/java -name MainActivity.java -delete
cp native/*.java "$pkgdir/"

python3 - "$version" <<'PY'
import re, sys
v = sys.argv[1]
m = 'android/app/src/main/AndroidManifest.xml'
s = open(m).read()
share = '''
            <intent-filter>
                <action android:name="android.intent.action.SEND" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="text/plain" />
            </intent-filter>
'''
# the launcher entry moves from MainActivity to one <activity-alias> per theme and accent, .IconSalvia,
# .IconSalviaRosso… (the icon follows Tema; icons.py, native/AppIconPlugin.java); only Svizzero's, the default
# look, is on at install
launcher = re.search(r'\n\s*<intent-filter>\s*<action android:name="android.intent.action.MAIN" />\s*'
                     r'<category android:name="android.intent.category.LAUNCHER" />\s*</intent-filter>\n', s)
assert launcher, 'launcher intent-filter not found'
s = s[:launcher.start()] + '\n' + share + s[launcher.end():]
import glob, os
names = sorted(os.path.basename(f)[len('ic_launcher_'):-4] for f in glob.glob('native/res/mipmap-anydpi-v26/ic_launcher_*.xml'))
assert 'svizzero' in names and len(names) == 28, f'run apk/icons.py ({len(names)} icons)'
alias = lambda n: 'Icon' + ''.join(w.capitalize() for w in n.split('_'))
aliases = ''.join(f'''
        <activity-alias
            android:name=".{alias(n)}"
            android:targetActivity=".MainActivity"
            android:label="@string/app_name"
            android:icon="@mipmap/ic_launcher_{n}"
            android:roundIcon="@mipmap/ic_launcher_{n}"
            android:enabled="{'true' if n == 'svizzero' else 'false'}"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity-alias>
''' for n in names)
k = s.index('</activity>') + len('</activity>')
s = s[:k] + '\n' + aliases + s[k:]
s = s.replace('android:icon="@mipmap/ic_launcher"', 'android:icon="@mipmap/ic_launcher_svizzero"')
s = s.replace('android:roundIcon="@mipmap/ic_launcher_round"', 'android:roundIcon="@mipmap/ic_launcher_svizzero"')
assert 'intent.action.SEND' in s and s.count('category.LAUNCHER') == len(names), 'manifest not patched'
open(m, 'w').write(s)
g = 'android/app/build.gradle'
s = open(g).read()
s = re.sub(r'versionCode \d+', f'versionCode {v}', s)
s = re.sub(r'versionName "[^"]*"', f'versionName "v{v}"', s)
s = s.replace('minifyEnabled true', 'minifyEnabled false')
open(g, 'w').write(s)
PY

npx capacitor-assets generate --android \
  --iconBackgroundColor '#FFD23F' --iconBackgroundColorDark '#FFD23F' \
  --splashBackgroundColor '#151a1b' --splashBackgroundColorDark '#151a1b'
# the theme launcher icons (vector drawables, one per theme; native/res)
cp -r native/res/. android/app/src/main/res/
npx cap sync android

[ -z "${PALESTRA_NO_GRADLE:-}" ] || { echo "Android project ready in apk/android (no Gradle build)"; exit 0; }
(cd android && chmod +x gradlew && ./gradlew --no-daemon assembleRelease)

if [ -n "${PALESTRA_KEYSTORE:-}" ]; then
  ks="$(mktemp)"; echo "$PALESTRA_KEYSTORE" | base64 -d > "$ks"
  pass="${PALESTRA_KEYSTORE_PASSWORD:?PALESTRA_KEYSTORE_PASSWORD is not set}"; alias="${PALESTRA_KEY_ALIAS:-palestra}"
  echo signed > out-signing.txt
else
  # no key given: a throwaway one, good for checking the build but not for releasing (the next APK couldn't
  # install over this one)
  echo "::warning::No PALESTRA_KEYSTORE secret: signing with a throwaway key; this APK is not released."
  ks="$(mktemp -u)"; pass="throwaway"; alias="palestra"
  keytool -genkeypair -keystore "$ks" -alias "$alias" -keyalg RSA -keysize 2048 -validity 365 \
    -storepass "$pass" -keypass "$pass" -dname "CN=Palestra test" >/dev/null 2>&1
  echo throwaway > out-signing.txt
fi
tools="$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1)"
mkdir -p out
"$tools/zipalign" -f -p 4 android/app/build/outputs/apk/release/app-release-unsigned.apk out/aligned.apk
"$tools/apksigner" sign --ks "$ks" --ks-pass "pass:$pass" --ks-key-alias "$alias" --key-pass "pass:$pass" \
  --out out/palestra.apk out/aligned.apk
rm -f out/aligned.apk
"$tools/apksigner" verify out/palestra.apk
echo "v$version" > out/version.txt
mv out-signing.txt out/signing.txt
echo "Built apk/out/palestra.apk (v$version)"
