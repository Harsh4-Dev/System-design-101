#!/usr/bin/env bash
# Builds the whole site into dist/. Needs Rust with the wasm32-unknown-unknown target and wasm-bindgen 0.2.130.
set -e
cd "$(dirname "$0")"
[ -f /d/rust-toolchain/env.sh ] && source /d/rust-toolchain/env.sh
cargo build --release --target wasm32-unknown-unknown ${OFFLINE---offline}
rm -rf dist && mkdir -p dist
wasm-bindgen --target web --no-typescript --out-dir dist --out-name inkwork "${CARGO_TARGET_DIR:-target}/wasm32-unknown-unknown/release/inkwork.wasm"
cp -r web/* dist/
rm -f dist/art/index.json; touch dist/.nojekyll
# a new build gets new addresses, so that no browser mixes old and new parts
V=$(cat dist/inkwork.js dist/inkwork_bg.wasm dist/ui.css | md5sum | cut -c1-8); sed -i -E "s/(inkwork\.js|inkwork_bg\.wasm|ui\.css)/\1?v=$V/g" dist/index.html
ls -la dist | awk '{print $5, $9}'; du -sh dist
