#!/usr/bin/env python3
"""Writes the Android launcher icons, one per theme and accent (v50), into apk/native/res.

The mark is the dumbbell of icons/icon.svg. Without an accent picked in Tema, each theme has its own pair of
colours; with one, the mark takes the accent on the theme's ground (dark for Svizzero and Grafite, the light
page for Salvia and Sabbia, or their dark page when the accent wouldn't show on it). Keep THEMES and ACCENTS in
step with js/theme.js and css/themes.css. apk/build.sh adds one <activity-alias> per icon written here.
Run: python3 apk/icons.py
"""
import os, shutil

THEMES = {  # theme: (own background, own mark, ground for an accent, dark ground)
    'svizzero': ('#111111', '#FFFFFF', '#111111', '#111111'),
    'grafite': ('#17191B', '#D9C79A', '#17191B', '#17191B'),
    'salvia': ('#3D6A4E', '#FFFFFF', '#EEF1EC', '#121814'),
    'sabbia': ('#F3EFE8', '#1D1B18', '#F3EFE8', '#181613'),
}
ACCENTS = {'giallo': '#E9BC2E', 'blu': '#2F5BD3', 'verde': '#2F7D4F', 'terracotta': '#B04F2C', 'viola': '#6B4FD8', 'rosso': '#C8372D'}
DUMBBELL = 'M176,170v172M120,214v84M336,170v172M392,214v84M176,256h160'


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    a, b = lum(a), lum(b)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def icons():
    """{name: (background, mark)}: 'salvia', 'salvia_rosso', …"""
    out = {}
    for t, (bg, mark, ground, dark) in THEMES.items():
        out[t] = (bg, mark)
        for a, col in ACCENTS.items():
            out[f'{t}_{a}'] = (ground if contrast(ground, col) >= 2.5 else dark, col)
    return out


def write(res):
    shutil.rmtree(res, ignore_errors=True)
    for d in ('drawable', 'mipmap-anydpi-v26'):
        os.makedirs(f'{res}/{d}')
    for name, (bg, mark) in icons().items():
        with open(f'{res}/drawable/ic_palestra_{name}_fg.xml', 'w') as f:
            f.write(f'''<?xml version="1.0" encoding="utf-8"?>
<!-- written by apk/icons.py: the dumbbell of icons/icon.svg in the middle 72dp of a 108dp layer -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <group android:translateX="18" android:translateY="18" android:scaleX="0.140625" android:scaleY="0.140625">
        <path android:pathData="{DUMBBELL}" android:strokeColor="{mark}" android:strokeWidth="40"
            android:strokeLineCap="round" android:fillColor="#00000000" />
    </group>
</vector>
''')
        with open(f'{res}/drawable/ic_palestra_{name}_bg.xml', 'w') as f:
            f.write(f'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android"><solid android:color="{bg}" /></shape>
''')
        with open(f'{res}/mipmap-anydpi-v26/ic_launcher_{name}.xml', 'w') as f:
            f.write(f'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_palestra_{name}_bg" />
    <foreground android:drawable="@drawable/ic_palestra_{name}_fg" />
    <monochrome android:drawable="@drawable/ic_palestra_{name}_fg" />
</adaptive-icon>
''')


if __name__ == '__main__':
    write(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'native', 'res'))
    print(len(icons()), 'icons')
