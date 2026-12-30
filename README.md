# Inkwork

Build the internet by hand. It starts with two houses and one wire, and ends with three regions, undersea cables and halls
of GPUs. One unbroken world, drawn in ink, different for every seed. 16 chapters, 8 commissions, 39 coding exercises in
JavaScript or Python.

![The first town at night](preview.png)

## Play

Double-click `start.cmd`, or run `node serve.mjs` and open <http://127.0.0.1:5173>.

- **Watch** on the first page (or the play button at the top) lets the story run by itself: it is read aloud, builds each
  step, opens the machines and writes the code. Space pauses it. Do a step yourself at any time; it goes on afterwards.
- Every step names the idea behind it and the standard, paper or book it comes from.
- Drag from one machine to another to join them. Tap a machine for its options.
- Tap the dot over a machine to look inside, then any part to go deeper.
- Walk with WASD or the arrows, drag to look around, scroll to zoom.
- The arch at the top left holds chapters, exercises, commissions and the world's seed.
- `dev.cmd`, or `?dev` at the end of the address, shows the finished world with everything built and nothing hidden. It has
  every chapter open and leaves your own game alone. H hides the page.
- The page saves by itself. A link carries its world: `#seed=silver-arch-1983`. Add `?all` to open everything.

It needs a browser with WebGL 2 and WebAssembly. Fonts come from Google Fonts, and Python (Pyodide) from jsDelivr the first
time it is chosen; without them the game still runs.

## Put it online

`dist/` is the finished site: static files, relative paths, about 14 MB. It is meant to be committed.

- **Vercel**: import the repository. `vercel.json` points at `dist/`; nothing is built there.
- **GitHub Pages**: push to `main`, then choose *GitHub Actions* once under Settings, Pages. `.github/workflows/pages.yml` does the rest.
- **Anywhere else**: upload the contents of `dist/`.

## Build

`bash build.sh` makes `dist/` again. It needs Rust with the `wasm32-unknown-unknown` target and `wasm-bindgen` 0.2.130
(set `OFFLINE=` to let cargo fetch the one dependency). `bash tests/all.sh` runs every check; `quick` leaves out the browsers.

| Where | What |
| --- | --- |
| `src/world.rs` | the land: coasts, rivers, mountains, towns, roads, monuments, all from the seed |
| `src/physics.rs` | cables, falling machines, traffic, water, weather, the train |
| `src/sim.rs`, `src/algos.rs` | the running system: load, queues, failures, balancers, caches |
| `src/story.rs`, `data/` | chapters, machines, the library behind every part, the exercises |
| `src/tell.rs`, `src/words.rs` | the story that plays and speaks by itself |
| `src/live.rs`, `src/inside.rs` | the moving diagrams inside machines |
| `src/render.rs`, `src/shaders/` | the ink: WebGL 2 |
| `web/` | page, styles, the exercise runner and the finished pictures |
| `art/` | the Blender models, and `pack.py`, which turns renders into `web/art` |

Textures on the models are CC0 scans from Poly Haven, listed in `art/textures/SOURCES.md`.
