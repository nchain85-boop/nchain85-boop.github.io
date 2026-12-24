#!/bin/sh
# Copies what the page needs into the site's harbour/ folder.
set -e; cd "$(dirname "$0")"; D=${1:?folder}; sh build.sh; rm -f dist/dev.js; for d in data light tex fonts css dist stills js; do rm -rf "$D/$d"; done; mkdir -p "$D/light"; rm -f "$D/still.jpg"
cp -r data tex fonts css dist stills "$D/"; cp index.html favicon.svg README.md "$D/"; cp dist-licences.txt "$D/LICENCES.txt"; for f in light/*.webp; do case $f in light/boat.webp|light/quay.webp|light/sand.webp|light/sand-boat.webp|light/gull*) ;; *) cp "$f" "$D/light/";; esac; done
mkdir -p "$D/source/js" "$D/source/blender" "$D/source/tests" "$D/source/dev"; cp js/*.js "$D/source/js/"; cp -r js/lib "$D/source/js/"; rm -f "$D/source/js/proof.js" "$D/source/js/stage.js"; cp blender/*.py "$D/source/blender/"; cp -r blender/fonts "$D/source/blender/"; cp tests/* "$D/source/tests/"; cp dev/* "$D/source/dev/"; cp pack.mjs build.sh deploy.sh package.json "$D/source/"; du -sh "$D"
