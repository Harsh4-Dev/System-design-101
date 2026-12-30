//! Small shared things: numbers, the random source, hashing, smooth noise.
pub const TILE: f64 = 64.0;

pub fn clamp(v: f64, a: f64, b: f64) -> f64 { v.max(a).min(b) }
pub fn sat(v: f64) -> f64 { v.clamp(0.0, 1.0) }
pub fn lerp(a: f64, b: f64, t: f64) -> f64 { a + (b - a) * t }
pub fn smooth(a: f64, b: f64, x: f64) -> f64 { let t = sat((x - a) / (b - a)); t * t * (3.0 - 2.0 * t) }
/// moves a towards b at a rate that does not depend on the frame length
pub fn ease(a: f64, b: f64, k: f64, dt: f64) -> f64 { a + (b - a) * (1.0 - (-k * dt).exp()) }
/// tiles to ground pixels at zoom 1: x runs down-right on screen, y down-left
pub fn to_px(x: f64, y: f64) -> (f64, f64) { ((x - y) * TILE, (x + y) * TILE / 2.0) }
pub fn to_tile(px: f64, py: f64) -> (f64, f64) { ((px / 64.0 + py / 32.0) / 2.0, (py / 32.0 - px / 64.0) / 2.0) }

/// mulberry32: small, quick, the same on every machine
#[derive(Clone)]
#[derive(Default)] pub struct Rng(pub i32);
impl Rng {
    pub fn new(seed: u32) -> Self { Rng(seed as i32) }
    pub fn next(&mut self) -> f64 {
        self.0 = self.0.wrapping_add(0x6d2b79f5);
        let s = self.0 as u32;
        let mut t = (s ^ (s >> 15)).wrapping_mul(1 | s);
        t = t.wrapping_add((t ^ (t >> 7)).wrapping_mul(61 | t)) ^ t;
        (t ^ (t >> 14)) as f64 / 4294967296.0
    }
    pub fn range(&mut self, a: f64, b: f64) -> f64 { a + self.next() * (b - a) }
    pub fn below(&mut self, n: usize) -> usize { ((self.next() * n as f64) as usize).min(n.saturating_sub(1)) }
    pub fn chance(&mut self, p: f64) -> bool { self.next() < p }
}

pub fn hash(s: &str) -> u32 {
    let mut h: u32 = 2166136261;
    for c in s.encode_utf16() { h = (h ^ c as u32).wrapping_mul(16777619); }
    h ^= h >> 13;
    h = h.wrapping_mul(0x5bd1e995);
    h ^ (h >> 15)
}
/// a number for a grid cell, the same for ever
pub fn cell(seed: u32, x: i32, y: i32) -> u32 {
    let mut h = seed ^ (x as u32).wrapping_mul(0x9e3779b1) ^ (y as u32).wrapping_mul(0x85ebca77);
    h = (h ^ (h >> 15)).wrapping_mul(0x2c1b3c6d);
    h = (h ^ (h >> 12)).wrapping_mul(0x297a2d39);
    h ^ (h >> 15)
}
pub fn cell01(seed: u32, x: i32, y: i32) -> f64 { cell(seed, x, y) as f64 / 4294967296.0 }

/// gradient noise, about -1 to 1
#[derive(Clone, Copy)]
pub struct Noise(pub u32);
impl Noise {
    pub fn at(&self, x: f64, y: f64) -> f64 {
        let (i, j) = (x.floor(), y.floor());
        let (u, v) = (x - i, y - j);
        let (i, j) = (i as i32, j as i32);
        const G: [(f64, f64); 8] = [(1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0), (0.7071, 0.7071), (-0.7071, 0.7071), (0.7071, -0.7071), (-0.7071, -0.7071)];
        let g = |a: i32, b: i32, dx: f64, dy: f64| { let q = G[(cell(self.0, a, b) >> 7 & 7) as usize]; q.0 * dx + q.1 * dy };
        let f = |t: f64| t * t * t * (t * (t * 6.0 - 15.0) + 10.0);
        let (su, sv) = (f(u), f(v));
        let a = lerp(g(i, j, u, v), g(i + 1, j, u - 1.0, v), su);
        let b = lerp(g(i, j + 1, u, v - 1.0), g(i + 1, j + 1, u - 1.0, v - 1.0), su);
        lerp(a, b, sv) * 1.5
    }
    pub fn fbm(&self, x: f64, y: f64, octaves: u32) -> f64 {
        let (mut s, mut a, mut f, mut t) = (0.0, 1.0, 1.0, 0.0);
        for o in 0..octaves { s += a * Noise(self.0.wrapping_add(o * 7919)).at(x * f + o as f64 * 17.3, y * f - o as f64 * 9.1); t += a; a *= 0.5; f *= 2.03; }
        s / t
    }
    /// sharp crests, for mountains
    pub fn ridge(&self, x: f64, y: f64, octaves: u32) -> f64 {
        let (mut s, mut a, mut f, mut t) = (0.0, 1.0, 1.0, 0.0);
        for o in 0..octaves { let n = 1.0 - Noise(self.0.wrapping_add(o * 104729)).at(x * f, y * f).abs(); s += a * n * n; t += a; a *= 0.5; f *= 2.1; }
        s / t
    }
}

pub fn fmt(n: f64) -> String {
    if n >= 1e6 { let v = n / 1e6; if n < 1e7 { format!("{:.1}M", v) } else { format!("{:.0}M", v) } }
    else if n >= 1e3 { let v = n / 1e3; if n < 1e4 { format!("{:.1}k", v) } else { format!("{:.0}k", v) } }
    else { format!("{}", n.round()) }
}
pub fn ms(n: f64) -> String { if n >= 1000.0 { format!("{:.1} s", n / 1000.0) } else if n >= 10.0 { format!("{:.0} ms", n) } else { format!("{:.1} ms", n) } }
