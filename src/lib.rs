//! Inkwork: build the internet by hand, from one wire to the whole world.
#![allow(clippy::type_complexity, clippy::too_many_arguments, clippy::collapsible_if)]
pub mod algos;
pub mod data;
pub mod faces;
pub mod json;
pub mod kinds;
pub mod physics;
pub mod seed;
pub mod sim;
pub mod spr;
pub mod story;
pub mod util;
pub mod words;
pub mod world;
// what only a browser can do
#[cfg(target_arch = "wasm32")] pub mod app;
#[cfg(target_arch = "wasm32")] pub mod editor;
#[cfg(target_arch = "wasm32")] pub mod inside;
#[cfg(target_arch = "wasm32")] pub mod live;
#[cfg(target_arch = "wasm32")] pub mod pen;
#[cfg(target_arch = "wasm32")] pub mod render;
#[cfg(target_arch = "wasm32")] pub mod tell;
#[cfg(target_arch = "wasm32")] pub mod dev;
#[cfg(target_arch = "wasm32")] pub mod ui;
#[cfg(target_arch = "wasm32")] pub mod web;
