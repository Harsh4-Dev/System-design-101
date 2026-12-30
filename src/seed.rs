//! A world has a name: adjective-noun-number. Land, town and trees can also be rolled one by one.
use crate::util::hash;
const A: &[&str] = &["moss", "lantern", "willow", "heron", "copper", "cedar", "signal", "temple", "autumn", "silver", "quiet", "river", "cloud", "ember", "plum", "stone"];
const B: &[&str] = &["arch", "harbour", "bridge", "rain", "moon", "gate", "wind", "mist", "shore", "bell", "wire", "reed", "dusk", "tide", "tower", "spring"];
pub const PARTS: [&str; 3] = ["land", "town", "green"];
#[derive(Clone, PartialEq, Debug, Default)]
pub struct Seed { pub seed: String, pub part: [String; 3] }
impl Seed {
    pub fn random(mut f: impl FnMut() -> f64) -> String { let a = A[(f() * A.len() as f64) as usize % A.len()]; let b = B[(f() * B.len() as f64) as usize % B.len()]; format!("{a}-{b}-{}", (f() * 9000.0 + 1000.0) as i32) }
    /// from a page address: seed=...&land=...
    pub fn read(h: &str) -> Option<Seed> { let mut s = Seed::default(); for q in h.trim_start_matches(['#', '?']).split('&') { let Some((k, v)) = q.split_once('=') else { continue }; let v: String = plain(v).trim().chars().take(80).collect(); if k == "seed" { s.seed = v; } else if let Some(i) = PARTS.iter().position(|p| *p == k) { s.part[i] = v; } } (!s.seed.is_empty()).then_some(s) }
    pub fn text(&self) -> String { let mut t = format!("seed={}", code(&self.seed)); for (k, v) in PARTS.iter().zip(&self.part) { if !v.is_empty() { t += &format!("&{k}={}", code(v)); } } t }
    pub fn of(&self, i: usize) -> u32 { hash(&format!("{}/{}", if self.part[i].is_empty() { &self.seed } else { &self.part[i] }, PARTS[i])) }
}
fn code(s: &str) -> String { s.bytes().map(|b| if b.is_ascii_alphanumeric() || b"-_.~".contains(&b) { (b as char).to_string() } else { format!("%{b:02X}") }).collect() }
fn plain(s: &str) -> String { let b = s.as_bytes(); let mut o = vec![]; let mut i = 0; while i < b.len() { if b[i] == b'%' { if let Some(v) = s.get(i + 1..i + 3).and_then(|h| u8::from_str_radix(h, 16).ok()) { o.push(v); i += 3; continue; } } o.push(if b[i] == b'+' { b' ' } else { b[i] }); i += 1; } String::from_utf8_lossy(&o).into_owned() }
#[cfg(test)]
mod tests { use super::*; #[test] fn a_seed_survives_the_address() { let s = Seed { seed: "Ünder & over 100%".into(), part: ["a b".into(), String::new(), "ok-1".into()] }; assert_eq!(Seed::read(&format!("#{}", s.text())), Some(s)); assert_eq!(Seed::read("#land=x"), None); let mut r = crate::util::Rng::new(3); assert_eq!(Seed::random(|| r.next()).split('-').count(), 3); } }
