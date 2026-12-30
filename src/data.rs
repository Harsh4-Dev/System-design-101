//! The words of the game, kept as data beside the code.
use crate::json::Json;
use std::sync::OnceLock;
macro_rules! file { ($n:ident, $p:literal) => { pub fn $n() -> &'static Json { static J: OnceLock<Json> = OnceLock::new(); J.get_or_init(|| Json::parse(include_str!($p)).expect($p)) } } }
file!(kinds, "../data/kinds.json");
file!(chapters, "../data/chapters.json");
file!(library, "../data/library.json");
file!(challenges, "../data/challenges.json");
pub fn challenge(id: &str) -> Option<&'static Json> { challenges().arr().iter().find(|c| c.get("id").str() == id) }
