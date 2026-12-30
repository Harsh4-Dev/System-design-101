#!/usr/bin/env bash
# Everything that can be checked: the rules, the land, every exercise, then every chapter in real browsers (light, dark, phone).
# The parts do not depend on each other, so they run side by side. Ends with an error if any of them fails.
cd "$(dirname "$0")/.."; [ -f /d/rust-toolchain/env.sh ] && source /d/rust-toolchain/env.sh && export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target}"; mkdir -p build/see/in; bad=0
cargo test --release ${OFFLINE---offline} --no-run > build/cargo.log 2>&1 || { grep -A9 "^error" build/cargo.log; exit 1; }   # built first: building takes every core and would slow the browsers down
(cargo test --release ${OFFLINE---offline} --no-fail-fast > build/cargo.log 2>&1; echo $? > build/cargo.code) & A=$!
node tests/runner.mjs > build/runner.log 2>&1 & B=$!; C=()
if [ "$1" != quick ]; then python tests/walk.py "${1:-0}"; for w in 0 1 2; do (node serve.mjs $((8123 + w)) > /dev/null & S=$!; sleep 1; node tests/shoot.mjs build/w$w.json > build/w$w.log 2>&1; kill $S) & C+=($!); done; fi
wait $A; grep -E "^test |FAILED|panicked|^error" build/cargo.log; [ "$(cat build/cargo.code)" = 0 ] || { echo "The Rust tests fail."; bad=1; }
wait $B || bad=1; tail -n1 build/runner.log
if [ "$1" != quick ]; then wait "${C[@]}"; if grep -hv '^saved\|^1$\|^0$\|"bad":\[\],"glerr":0' build/w?.log; then echo "Something is wrong above."; bad=1; elif [ "$(grep -h '"bad":\[\],"glerr":0' build/w?.log | wc -l)" -lt 24 ]; then echo "Some chapters did not finish."; bad=1; else echo "All 24 chapters play."; fi
  python tests/tell.py; C=(); for w in 0 1 2; do (node serve.mjs $((8133 + w)) > /dev/null & S=$!; sleep 1; node tests/shoot.mjs build/t$w.json > build/t$w.log 2>&1; kill $S) & C+=($!); done; wait "${C[@]}"   # then the story plays them by itself
  if grep -hv '^saved\|^1$\|^0$\|"bad":\[\]' build/t?.log; then echo "The story does not play by itself."; bad=1; elif [ "$(grep -h '"bad":\[\]' build/t?.log | wc -l)" -lt 28 ]; then echo "The story did not finish."; bad=1; else echo "The story plays all 24 chapters by itself."; fi; fi
exit $bad
