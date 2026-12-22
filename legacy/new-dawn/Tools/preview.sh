#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
: "${WASI_SDK_PATH:?Set WASI_SDK_PATH to your WASI SDK 25 directory}"
python3 Tools/prepare.py
dest=Saved/Preview
src=Source/ThreeKingdomNewDawn
sdk="$WASI_SDK_PATH"
"$sdk/bin/clang++" -isystem "$sdk/share/wasi-sysroot/include/wasm32-wasi/c++/v1" \
    -std=c++20 -O3 -Wall -Wextra -Werror -mexec-model=reactor -Wl,--strip-all \
    -I"$src" "$src/Battle.cpp" "$src/Campaign.cpp" Preview/Bridge.cpp -o "$dest/game.wasm"
lib=node_modules/three
mkdir -p "$dest/loaders" "$dest/utils"
cp "$lib"/build/three.core.min.js "$lib"/build/three.module.min.js "$dest/"
cp "$lib/LICENSE" "$dest/THREE-LICENSE.txt"
cp "$lib/examples/jsm/loaders/GLTFLoader.js" "$dest/loaders/"
cp "$lib/examples/jsm/utils/BufferGeometryUtils.js" "$dest/utils/"
cp Art/Boss/*.glb Art/Heroes/*-front.png Preview/*.js Preview/*.html Preview/*.css "$dest/"
