//! Things that move by the rules of the real world. One tile is five metres, so gravity here is 1.96 tiles per second
//! squared; ropes hang and swing, dropped machines land with a bounce, water carries rings, drivers brake for each other.
use crate::spr::{self, *};
use crate::util::{clamp, ease, lerp, sat, smooth, Noise, Rng};
use crate::world::{Seg, World, RAIL};

pub const G: f64 = 9.81 / 5.0;
pub type V3 = [f64; 3];
pub fn add(a: V3, b: V3) -> V3 { [a[0] + b[0], a[1] + b[1], a[2] + b[2]] }
pub fn sub(a: V3, b: V3) -> V3 { [a[0] - b[0], a[1] - b[1], a[2] - b[2]] }
pub fn mul(a: V3, k: f64) -> V3 { [a[0] * k, a[1] * k, a[2] * k] }
pub fn len(a: V3) -> f64 { (a[0] * a[0] + a[1] * a[1] + a[2] * a[2]).sqrt() }

/// the wind: steady, with gusts that travel over the land
/// `gone` is how far the air has come. Whatever drifts must use it: time * wind would leap with every change of the wind, and more so the longer the game runs
pub struct Wind { pub x: f64, pub y: f64, pub gone: (f64, f64), n: Noise, t: f64 }
impl Wind {
    pub fn new(seed: u32) -> Self { Wind { x: 0.0, y: 0.0, gone: (0.0, 0.0), n: Noise(seed ^ 0x71d), t: 0.0 } }
    pub fn step(&mut self, dt: f64) { self.t += dt; let a = 0.6 + self.n.at(self.t * 0.013, 3.0) * 1.4; let s = 0.55 + self.n.at(self.t * 0.07, 9.0) * 0.45; self.x = a.cos() * s; self.y = a.sin() * s; self.gone.0 += self.x * dt; self.gone.1 += self.y * dt; }
    pub fn at(&self, x: f64, y: f64) -> (f64, f64) { let g = 1.0 + self.n.at(x * 0.09 - self.gone.0 * 0.9, y * 0.09 - self.gone.1 * 0.9) * 0.9; (self.x * g, self.y * g) }
    pub fn strength(&self) -> f64 { self.x.hypot(self.y) }
}

/// a rope of points held apart at fixed lengths (Verlet integration)
#[derive(Clone, Debug)]
pub struct Rope { pub p: Vec<V3>, was: Vec<V3>, pub rest: f64, pub ends: (bool, bool), pub weight: f64, pub still: f64 }
impl Rope {
    /// hung between two points, `slack` longer than the straight line
    pub fn new(a: V3, b: V3, n: usize, slack: f64) -> Rope { let l = len(sub(b, a)) * (1.0 + slack); let sag = (3.0 / 8.0 * l * l * slack.max(0.0001)).sqrt(); let p: Vec<V3> = (0..n).map(|i| { let t = i as f64 / (n - 1) as f64; [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t) - 4.0 * sag * t * (1.0 - t)] }).collect(); Rope { was: p.clone(), rest: l / (n - 1) as f64, p, ends: (true, true), weight: 1.0, still: 0.0 } }
    pub fn step(&mut self, dt: f64, wind: (f64, f64), floor: Option<&dyn Fn(f64, f64) -> f64>) {
        let n = self.p.len(); let k = 0.994f64.powf(dt * 60.0); for i in 0..n { if (i == 0 && self.ends.0) || (i == n - 1 && self.ends.1) { self.was[i] = self.p[i]; continue; } let p = self.p[i]; let v = mul(sub(p, self.was[i]), k); let f = [wind.0 * 0.5 / self.weight, wind.1 * 0.5 / self.weight, -G]; self.was[i] = p; self.p[i] = add(add(p, v), mul(f, dt * dt)); }
        for _ in 0..14 { for i in 1..n { let d = sub(self.p[i], self.p[i - 1]); let l = len(d).max(1e-9); let e = (l - self.rest) / l; let (a, b) = (i == 1 && self.ends.0, i == n - 1 && self.ends.1); let (wa, wb) = match (a, b) { (true, true) => (0.0, 0.0), (true, false) => (0.0, 1.0), (false, true) => (1.0, 0.0), _ => (0.5, 0.5) }; self.p[i - 1] = add(self.p[i - 1], mul(d, e * wa)); self.p[i] = sub(self.p[i], mul(d, e * wb)); } }
        if let Some(f) = floor { for i in 0..n { let z = f(self.p[i][0], self.p[i][1]); if self.p[i][2] < z { let v = self.p[i][2] - self.was[i][2]; self.p[i][2] = z; self.was[i][2] = z + v * 0.25; for a in 0..2 { self.was[i][a] = lerp(self.was[i][a], self.p[i][a], 0.6); } } } }
        self.still = (0..n).map(|i| len(sub(self.p[i], self.was[i]))).fold(0.0, f64::max) / dt.max(1e-6);
    }
    /// lay it out point by point, at rest
    pub fn set(&mut self, p: Vec<V3>) { self.was = p.clone(); self.p = p; }
    pub fn length(&self) -> f64 { self.p.windows(2).map(|w| len(sub(w[1], w[0]))).sum() }
}

/// something falling onto the ground: it bounces a little and squashes as it lands
#[derive(Clone, Copy, Debug)]
pub struct Fall { pub z: f64, v: f64, pub squash: f64, sv: f64, pub hit: bool }
impl Fall {
    pub fn from(z: f64) -> Fall { Fall { z, v: 0.0, squash: 0.0, sv: 0.0, hit: false } }
    /// true at the moment it first touches the ground
    pub fn step(&mut self, dt: f64) -> bool { let mut first = false; self.v -= G * 3.4 * dt; self.z += self.v * dt; if self.z < 0.0 { self.z = 0.0; if self.v < -0.25 { self.sv += self.v * 0.35; self.v *= -0.28; } else { self.v = 0.0; } if !self.hit { self.hit = true; first = true; } } self.sv += (-self.squash * 260.0 - self.sv * 17.0) * dt; self.squash = clamp(self.squash + self.sv * dt, -0.12, 0.12); first }
    pub fn done(&self) -> bool { self.hit && self.z == 0.0 && self.squash.abs() < 0.0015 && self.sv.abs() < 0.02 }
}

/// a load on a rope: the crane's box, a hanging lantern
#[derive(Clone, Copy, Debug, Default)]
pub struct Swing { pub a: f64, pub v: f64 }
impl Swing { pub fn step(&mut self, dt: f64, length: f64, pull: f64) { self.v += (-(G / length) * self.a.sin() - pull / length * self.a.cos() - self.v * 0.35) * dt; self.a = clamp(self.a + self.v * dt, -1.2, 1.2); } }

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Bit { Smoke, Dust, Drop, Splash, Leaf, Spark, Petal }
#[derive(Clone, Copy, Debug)]
pub struct Particle { pub p: V3, pub v: V3, pub t: f64, pub life: f64, pub size: f64, pub kind: Bit, pub seed: f64, pub spin: f64 }

/// rings on water: a small height field that waves run over
pub const POND: usize = 128;
pub struct Pond { pub h: Vec<f32>, v: Vec<f32>, pub ox: i32, pub oy: i32, pub live: f32, acc: f64 }
/// points per tile in the pond
pub const PR: f64 = 2.0;
impl Default for Pond { fn default() -> Self { Pond { h: vec![0.0; POND * POND], v: vec![0.0; POND * POND], ox: 0, oy: 0, live: 0.0, acc: 0.0 } } }
impl Pond {
    /// follow the view, carrying the rings along
    pub fn centre(&mut self, x: f64, y: f64) {
        let half = POND as f64 / PR / 2.0; let (nx, ny) = (((x - half) / 4.0).round() as i32 * 4, ((y - half) / 4.0).round() as i32 * 4); let (dx, dy) = ((nx - self.ox) * PR as i32, (ny - self.oy) * PR as i32); if dx == 0 && dy == 0 { return; } self.ox = nx; self.oy = ny; if self.live < 1e-4 { return; }
        let n = POND as i32; for m in [&mut self.h, &mut self.v] { let o = m.clone(); for j in 0..n { for i in 0..n { let (a, b) = (i + dx, j + dy); m[(j * n + i) as usize] = if a >= 0 && b >= 0 && a < n && b < n { o[(b * n + a) as usize] } else { 0.0 }; } } }
    }
    pub fn poke(&mut self, x: f64, y: f64, r: f64, f: f64) { let (u, v) = ((x - self.ox as f64) * PR, (y - self.oy as f64) * PR); let q = (r * PR).ceil() as i32 + 1; for j in -q..=q { for i in -q..=q { let (a, b) = (u.floor() as i32 + i, v.floor() as i32 + j); if a < 1 || b < 1 || a > POND as i32 - 2 || b > POND as i32 - 2 { continue; } let d = (a as f64 - u).hypot(b as f64 - v) / PR; if d < r { self.v[(b * POND as i32 + a) as usize] += (f * (1.0 + (d / r * std::f64::consts::PI).cos()) * 0.5) as f32; } } } self.live = self.live.max(f.abs() as f32); }
    pub fn step(&mut self, dt: f64) { if self.live < 1e-4 { return; } self.acc = (self.acc + dt).min(0.1); while self.acc > 1.0 / 60.0 { self.acc -= 1.0 / 60.0; self.tick(); } }
    fn tick(&mut self) {
        const N: usize = POND; let c = 0.22f32; for j in 1..N - 1 { for i in 1..N - 1 { let k = j * N + i; let l = self.h[k - 1] + self.h[k + 1] + self.h[k - N] + self.h[k + N] - 4.0 * self.h[k]; self.v[k] = (self.v[k] + c * l) * 0.986; } } let mut m = 0f32;
        for j in 1..N - 1 { for i in 1..N - 1 { let k = j * N + i; let e = (i.min(j).min(N - 1 - i).min(N - 1 - j) as f32 / 10.0).min(1.0); self.h[k] = (self.h[k] + self.v[k]) * (0.94 + 0.06 * e) * 0.998; m = m.max(self.h[k].abs()); } } self.live = m;
    }
    pub fn at(&self, x: f64, y: f64) -> f64 { let (u, v) = ((x - self.ox as f64) * PR, (y - self.oy as f64) * PR); if u < 1.0 || v < 1.0 || u > POND as f64 - 2.0 || v > POND as f64 - 2.0 { return 0.0; } self.h[v as usize * POND + u as usize] as f64 }
}

/// something that travels: on wheels, on foot, afloat or in the air
#[derive(Clone, Debug)]
pub struct Mover { pub s: u16, pub x: f64, pub y: f64, pub z: f64, pub a: f64, pub v: f64, pub top: f64, seg: Option<Seg>, d: f64, way: f64, side: f64, pub step: f64, pub seed: f64, pub wait: f64, pub roll: f64, pub fade: f64, pub what: Go }
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Go { Drive, Walk, Float, Fly, Graze }

/// the engineer the player walks around as
#[derive(Clone, Debug, Default)]
pub struct Walker { pub x: f64, pub y: f64, pub z: f64, pub vx: f64, pub vy: f64, pub a: f64, pub step: f64, pub to: Option<(f64, f64)>, stuck: f64 }

#[derive(Clone, Debug, Default)]
pub struct Train { pub d: Vec<f64>, v: Vec<f64>, way: f64, pub wait: f64 }

pub struct Life { pub wind: Wind, pub pond: Pond, pub movers: Vec<Mover>, pub bits: Vec<Particle>, pub me: Walker, pub wires: Vec<Rope>, pub train: Train, roads: Vec<Seg>, at: (f64, f64), due: f64, rnd: Rng, pub rain: f64, near_wires: Vec<Vec<(f64, f64)>> }

/// the way a turn a (in the ground plane) looks: which of n pictures to show. Picture 0 faces +y, which is down and to the
/// left on the page; the next ones turn towards the reader and on to +x, down and to the right
pub fn facing(a: f64, n: usize) -> usize { let t = (std::f64::consts::FRAC_PI_2 - a) / std::f64::consts::TAU * n as f64; (t.round() as i64).rem_euclid(n as i64) as usize }
/// along a road, one way or the other
fn along(s: &Seg, way: f64) -> f64 { ((s.b.1 - s.a.1) * way).atan2((s.b.0 - s.a.0) * way) }
fn turn(a: f64, b: f64, k: f64, dt: f64) -> f64 { let mut d = (b - a) % std::f64::consts::TAU; if d > std::f64::consts::PI { d -= std::f64::consts::TAU; } if d < -std::f64::consts::PI { d += std::f64::consts::TAU; } a + d * (1.0 - (-k * dt).exp()) }

impl Life {
    pub fn new(seed: u32) -> Life { Life { wind: Wind::new(seed), pond: Pond::default(), movers: vec![], bits: vec![], me: Walker { x: -6.5, y: 7.2, ..Default::default() }, wires: vec![], train: Train { d: vec![20.0, 18.58, 17.16, 15.74, 14.32], v: vec![0.0; 5], way: 1.0, wait: 2.0 }, roads: vec![], at: (1e9, 1e9), due: 0.0, rnd: Rng::new(seed ^ 0xbee), rain: 0.0, near_wires: vec![] } }
    /// look around for roads and wires near the view, and keep the streets peopled
    pub fn gather(&mut self, w: &mut World, x: f64, y: f64, dt: f64, busy: f64) {
        if (x - self.at.0).hypot(y - self.at.1) > 6.0 { self.at = (x, y); self.roads = w.roads_near(x, y).into_iter().filter(|s| { let (x0, x1, y0, y1) = (s.a.0.min(s.b.0), s.a.0.max(s.b.0), s.a.1.min(s.b.1), s.a.1.max(s.b.1)); x > x0 - 42.0 && x < x1 + 42.0 && y > y0 - 42.0 && y < y1 + 42.0 }).collect();
            let poles = w.wires_near(x, y); if poles != self.near_wires { self.wires.clear(); for p in &poles { for q in p.windows(2) { let (a, b) = (q[0], q[1]); if (a.0 - b.0).hypot(a.1 - b.1) > 7.5 { continue; } let (za, zb) = (w.deck(a.0, a.1) + 1.62, w.deck(b.0, b.1) + 1.62); let along = (a.1 - b.1).abs() < 0.1; for o in [-0.17, 0.0, 0.17] { let (ox, oy) = if along { (0.0, o) } else { (o, 0.0) }; self.wires.push(Rope::new([a.0 + ox, a.1 + oy, za], [b.0 + ox, b.1 + oy, zb], 9, 0.006)); } } } self.near_wires = poles; } }
        self.movers.retain(|m| (m.x - x).hypot(m.y - y) < 48.0 && m.fade > -0.5); self.due -= dt; if self.due > 0.0 { return; } self.due = 0.12; let count = |g: Go, l: &Vec<Mover>| l.iter().filter(|m| m.what == g).count(); let r = &mut self.rnd;
        let spot = |r: &mut Rng| { let a = r.range(0.0, 6.283); let q = 8.0 + r.next() * 34.0; (x + a.cos() * q, y + a.sin() * q) };
        if !self.roads.is_empty() { let drive = count(Go::Drive, &self.movers) < (14.0 + busy * 16.0) as usize; let walk = count(Go::Walk, &self.movers) < (26.0 + busy * 10.0) as usize; if drive || walk { let s = self.roads[r.below(self.roads.len())]; if s.len() > 5.0 { let d = r.next() * s.len(); let (px, py) = s.at(d); let foot = walk && (!drive || r.chance(0.6)); if (px - x).hypot(py - y) < 42.0 && w.seen_at(px, py) > 0.6 && w.known(px, py).is_some() {
            if foot { const F: [u16; 9] = [ASHA, BEN, KID, ELDER, CLERK, TECH, FARMER, CARRIER, LADY]; let town = w.known(px, py).is_some_and(|c| c.things.iter().any(|t| t.foot.0 > 1)); if town || r.chance(0.12) { let s0 = F[r.below(9)]; let way = if r.chance(0.5) { 1.0 } else { -1.0 }; self.movers.push(Mover { s: s0, x: px, y: py, z: 0.0, a: along(&s, way), v: 0.0, top: r.range(0.2, 0.34) * if s0 == ELDER { 0.7 } else if s0 == KID { 1.3 } else { 1.0 }, seg: Some(s), d, way, side: (s.w + r.range(0.0, 0.32)) * if r.chance(0.5) { 1.0 } else { -1.0 }, step: r.next() * 8.0, seed: r.next(), wait: 0.0, roll: 0.0, fade: 0.0, what: Go::Walk }); } }
            else if s.w > 0.35 { let q = r.next(); let (sp, top) = if q < 0.42 { (CAR, 2.0) } else if q < 0.62 { (VAN, 1.7) } else if q < 0.84 { (BIKE, 0.95) } else { (CART, 0.45) }; let way = if r.chance(0.5) { 1.0 } else { -1.0 }; self.movers.push(Mover { s: sp, x: px, y: py, z: 0.0, a: along(&s, way), v: top * 0.5, top: top * r.range(0.8, 1.1), seg: Some(s), d, way, side: 0.0, step: 0.0, seed: r.next(), wait: 0.0, roll: 0.0, fade: 0.0, what: Go::Drive }); }
        } } } }
        if count(Go::Fly, &self.movers) < 15 { let (px, py) = spot(r); for _ in 0..5 { self.movers.push(Mover { s: DOG, x: px + r.range(-2.0, 2.0), y: py + r.range(-2.0, 2.0), z: r.range(3.0, 5.0), a: r.range(0.0, 6.283), v: 1.4, top: r.range(1.2, 1.7), seg: None, d: 0.0, way: 1.0, side: 0.0, step: r.next() * 6.0, seed: r.next(), wait: 0.0, roll: 0.0, fade: 0.0, what: Go::Fly }); } }
        if count(Go::Float, &self.movers) < 7 { let (px, py) = spot(r); let deep = w.known(px, py).map(|c| c.wet(px, py)).unwrap_or(-1.0); if deep > 1.6 && w.seen_at(px, py) > 0.4 { let big = deep > 2.9 && r.chance(0.25) && w.base(px, py).water > 9.0; self.movers.push(Mover { s: if big { SHIP } else { SAIL }, x: px, y: py, z: 0.0, a: r.range(0.0, 6.283), v: 0.1, top: if big { 0.4 } else { 0.5 }, seg: None, d: 0.0, way: 1.0, side: 0.0, step: 0.0, seed: r.next(), wait: 0.0, roll: 0.0, fade: 0.0, what: Go::Float }); } }
    }
    pub fn step(&mut self, w: &mut World, dt: f64) {
        self.wind.step(dt); let wind = (self.wind.x, self.wind.y); for r in &mut self.wires { let m = r.p[4]; let g = self.wind.at(m[0], m[1]); r.step(dt, (g.0 * 0.7, g.1 * 0.7), None); }
        self.drive(w, dt); self.fly(dt); self.float(w, dt); self.rail(w, dt); if self.rain > 0.0 { for _ in 0..(self.rain * 5.0) as i32 { let (x, y) = (self.pond.ox as f64 + self.rnd.next() * 64.0, self.pond.oy as f64 + self.rnd.next() * 64.0); self.pond.poke(x, y, 0.8, 0.012); } } self.pond.step(dt);
        for b in &mut self.bits { b.t += dt / b.life; match b.kind { Bit::Smoke => { let k = 1.0 - (-0.8 * dt).exp(); b.v[0] += (wind.0 * 0.8 - b.v[0]) * k; b.v[1] += (wind.1 * 0.8 - b.v[1]) * k; b.v[2] += (0.42 * (1.0 - b.t * 0.6) - b.v[2]) * k; } Bit::Dust => { b.v = mul(b.v, (-3.0 * dt).exp()); } Bit::Leaf | Bit::Petal => { b.v[2] += (-0.35 - b.v[2]) * dt * 3.0; b.v[0] += (wind.0 + (b.t * 19.0 + b.seed * 9.0).sin() * 0.6 - b.v[0]) * dt * 2.0; b.v[1] += (wind.1 + (b.t * 17.0 + b.seed * 5.0).cos() * 0.6 - b.v[1]) * dt * 2.0; } _ => b.v[2] -= G * dt } b.p = add(b.p, mul(b.v, dt)); b.spin += dt * (1.0 + b.seed); }
        let mut splash = vec![]; for b in &mut self.bits { if b.p[2] < 0.0 && !matches!(b.kind, Bit::Smoke | Bit::Dust) { if b.kind == Bit::Drop && b.v[2] < -0.5 { splash.push((b.p, b.size)); b.t = 1.0; } b.p[2] = 0.0; b.v = [0.0; 3]; } } for (p, s) in splash { if w.known(p[0], p[1]).is_some_and(|c| c.wet(p[0], p[1]) > 0.1) { self.pond.poke(p[0], p[1], 0.7, 0.05 * s); } for _ in 0..3 { let v = [self.rnd.range(-0.4, 0.4), self.rnd.range(-0.4, 0.4), self.rnd.range(0.3, 0.7)]; self.puff(p, v, Bit::Splash, 0.4, s * 0.4); } } self.bits.retain(|b| b.t < 1.0);
    }
    pub fn puff(&mut self, p: V3, v: V3, kind: Bit, life: f64, size: f64) { if self.bits.len() < 420 { let seed = self.rnd.next(); self.bits.push(Particle { p, v, t: 0.0, life, size, kind, seed, spin: seed * 6.0 }); } }
    pub fn dust(&mut self, x: f64, y: f64, z: f64, r: f64) { for i in 0..12 { let a = i as f64 * 0.5236 + self.rnd.next(); self.puff([x + a.cos() * r * 0.6, y + a.sin() * r * 0.6, z + 0.05], [a.cos() * 1.3 * r, a.sin() * 1.3 * r, 0.25], Bit::Dust, 0.9, 0.5 + r * 0.3); } }

    /// drivers keep the distance they need to stop (the intelligent driver model); walkers step aside for each other
    fn drive(&mut self, w: &mut World, dt: f64) {
        let l = self.movers.len(); let mut gap = vec![(9.0f64, 0.0f64); l]; let mut push = vec![0.0f64; l]; for i in 0..l { let m = &self.movers[i]; if !matches!(m.what, Go::Drive | Go::Walk) { continue; } let (c, s) = (m.a.cos(), m.a.sin()); for (j, o) in self.movers.iter().enumerate() { if i == j || matches!(o.what, Go::Fly | Go::Float) { continue; } let (dx, dy) = (o.x - m.x, o.y - m.y); if dx.abs() > 6.0 || dy.abs() > 6.0 { continue; } let (f, q) = (dx * c + dy * s, -dx * s + dy * c); if m.what == Go::Drive { if f > 0.0 && f < 6.0 && q.abs() < 0.26 { let v = o.v * (o.a - m.a).cos(); let room = if m.s == CART { 1.35 } else { 0.75 } + if o.s == CART && v < 0.0 { 0.6 } else { 0.0 }; if f - room < gap[i].0 { gap[i] = (f - room, v); } } } else if o.what == Go::Walk && f > 0.0 && f < 0.7 && q.abs() < 0.2 { push[i] += if q > 0.0 { -1.0 } else { 1.0 } * (0.7 - f); } }
            let (dx, dy) = (self.me.x - m.x, self.me.y - m.y); let (f, q) = (dx * c + dy * s, -dx * s + dy * c); if f > 0.0 && f < 5.0 && q.abs() < 0.35 { if m.what == Go::Drive { gap[i].0 = gap[i].0.min(f - 0.6); if gap[i].0 == f - 0.6 { gap[i].1 = 0.0; } } else if f < 0.6 { push[i] += if q > 0.0 { -0.6 } else { 0.6 }; } } }
        for i in 0..l {
            if !matches!(self.movers[i].what, Go::Drive | Go::Walk) { continue; } let mut m = self.movers[i].clone(); let Some(s) = m.seg else { continue }; let (g, ov) = gap[i];
            if m.what == Go::Drive { let (a, b) = (0.9, 1.3); let want = 0.35 + (m.v * 0.9 + m.v * (m.v - ov) / (2.0 * f64::sqrt(a * b))).max(0.0); let acc = a * (1.0 - (m.v / m.top).powi(4) - if g < 8.9 { (want / g.max(0.08)).powi(2) } else { 0.0 }); m.v = clamp(m.v + acc.max(-3.5) * dt, 0.0, m.top); m.roll = ease(m.roll, -acc * 0.03, 6.0, dt); if m.v < 0.02 { m.wait += dt; if m.wait > 9.0 { m.fade = -0.4; } } else { m.wait = 0.0; } } else { if m.wait > 0.0 { m.wait -= dt; m.v = ease(m.v, 0.0, 6.0, dt); } else { m.v = ease(m.v, m.top, 3.0, dt); if self.rnd.chance(dt * 0.03) { m.wait = self.rnd.range(1.0, 5.0); } } m.side = clamp(m.side + push[i] * dt * 1.2, -(s.w + 0.4), s.w + 0.4); if m.side.abs() < s.w - 0.05 && push[i] == 0.0 { m.side += m.side.signum() * dt * 0.2; } }
            m.d += m.v * m.way * dt; let end = m.d < 0.0 || m.d > s.len(); let (mut px, mut py) = s.at(clamp(m.d, 0.0, s.len()));
            if end || (m.what == Go::Drive && self.rnd.chance(dt * 0.25)) { // at a crossing: some turn off, some go on
                let l = s.len().max(0.1); let (hx, hy) = ((s.b.0 - s.a.0) / l * m.way, (s.b.1 - s.a.1) / l * m.way); let mut opts: Vec<(Seg, f64, f64)> = vec![]; for r in &self.roads { if r.a == s.a && r.b == s.b { continue; } let (dx, dy) = (r.b.0 - r.a.0, r.b.1 - r.a.1); let q = r.len().max(0.1); let (dx, dy) = (dx / q, dy / q); let t = clamp((px - r.a.0) * dx + (py - r.a.1) * dy, 0.0, q); let (cx, cy) = r.at(t); if (cx - px).hypot(cy - py) > 0.25 || m.what == Go::Drive && r.w <= 0.34 { continue; } let ahead = dx * hx + dy * hy; if t < q - 0.35 && ahead > -0.3 { opts.push((*r, t, 1.0)); } if t > 0.35 && ahead < 0.3 { opts.push((*r, t, -1.0)); } }
                if !opts.is_empty() { let (r, t, way) = opts[self.rnd.below(opts.len())]; m.way = way; m.seg = Some(r); m.d = t; if m.what == Go::Walk { m.side = (r.w + 0.1) * m.side.signum(); } } else if end { m.way = -m.way; m.d = clamp(m.d, 0.0, s.len()); }
                let r = m.seg.unwrap(); (px, py) = r.at(clamp(m.d, 0.0, r.len()));
            }
            let r = m.seg.unwrap(); let q = r.len().max(0.1); let (ux, uy) = ((r.b.0 - r.a.0) / q * m.way, (r.b.1 - r.a.1) / q * m.way); let side = if m.what == Go::Drive { r.w * 0.45 } else { m.side * m.way }; let (tx, ty) = (px - uy * side, py + ux * side); let k = 1.0 - (-7.0 * dt).exp(); let far = (tx - m.x).hypot(ty - m.y) > 1.5; if far && m.fade == 0.0 { m.x = tx; m.y = ty; } m.x += (tx - m.x) * k; m.y += (ty - m.y) * k; m.a = turn(m.a, uy.atan2(ux), 7.0, dt);
            if self.due < 0.03 || m.fade < 0.1 { m.z = w.deck(m.x, m.y); } m.step += dt * m.v * if m.what == Go::Walk { 23.0 } else { 8.0 }; if m.fade >= 0.0 { m.fade = (m.fade + dt * 1.6).min(1.0); } else { m.fade -= dt; } self.movers[i] = m;
        }
    }
    /// a flock: keep together, fly the same way, do not touch
    fn fly(&mut self, dt: f64) {
        let f: Vec<(usize, f64, f64, f64, f64, f64)> = self.movers.iter().enumerate().filter(|(_, m)| m.what == Go::Fly).map(|(i, m)| (i, m.x, m.y, m.z, m.a.cos() * m.v, m.a.sin() * m.v)).collect();
        for &(i, x, y, z, vx, vy) in &f { let (mut cx, mut cy, mut ax, mut ay, mut sx, mut sy, mut n) = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0); for &(j, ox, oy, oz, ux, uy) in &f { if i == j { continue; } let d = (ox - x).hypot(oy - y).hypot(oz - z); if d > 6.0 { continue; } n += 1.0; cx += ox; cy += oy; ax += ux; ay += uy; if d < 0.9 { sx += (x - ox) / d.max(0.05); sy += (y - oy) / d.max(0.05); } }
            let (mut fx, mut fy) = (self.wind.x * 0.1, self.wind.y * 0.1); if n > 0.0 { fx += (cx / n - x) * 0.22 + (ax / n - vx) * 0.8 + sx * 1.1; fy += (cy / n - y) * 0.22 + (ay / n - vy) * 0.8 + sy * 1.1; } let (hx, hy) = (self.at.0 - x, self.at.1 - y); if hx.hypot(hy) > 22.0 { fx += hx * 0.03; fy += hy * 0.03; } let m = &mut self.movers[i]; let (nx, ny) = (vx + fx * dt, vy + fy * dt); m.v = clamp(nx.hypot(ny), 0.8, m.top); let a = ny.atan2(nx); m.roll = ease(m.roll, clamp((a - m.a) * 9.0, -0.7, 0.7), 3.0, dt); m.a = a; m.x += a.cos() * m.v * dt; m.y += a.sin() * m.v * dt; m.z += (m.step * 0.21 + m.seed * 6.0).sin() * dt * 0.3; m.z = clamp(m.z, 2.4, 6.0); m.step += dt * 7.0; m.fade = (m.fade + dt).min(1.0); }
    }
    /// boats ride the water, lean with the wind, and turn away from the shore
    fn float(&mut self, w: &mut World, dt: f64) {
        for i in 0..self.movers.len() { if self.movers[i].what != Go::Float { continue; } let mut m = self.movers[i].clone(); let wet = |x: f64, y: f64| w.known(x, y).map(|c| c.wet(x, y)).unwrap_or(3.0); let (c, s) = (m.a.cos(), m.a.sin()); let look = if m.s == SHIP { 4.0 } else { 2.2 }; let (l, r, f) = (wet(m.x + (c - s) * look, m.y + (s + c) * look), wet(m.x + (c + s) * look, m.y + (s - c) * look), wet(m.x + c * look, m.y + s * look)); let shy = smooth(2.4, 0.8, f.min(l).min(r)); let want = m.a + if l > r { 1.0 } else { -1.0 } * shy * 1.4 + (m.step * 0.05 + m.seed * 9.0).sin() * 0.12; m.a = turn(m.a, want, 0.7, dt); m.v = ease(m.v, m.top * (1.0 - 0.7 * shy) * (0.4 + self.wind.strength()), 0.4, dt); m.x += c * m.v * dt; m.y += s * m.v * dt; if wet(m.x, m.y) < 0.5 { m.fade -= dt * 2.0; } else if m.fade >= 0.0 { m.fade = (m.fade + dt).min(1.0); }
            let h = self.pond.at(m.x, m.y); m.z = ease(m.z, h * 0.6 + (m.step * 1.1 + m.seed * 6.0).sin() * 0.02, 5.0, dt); m.roll = ease(m.roll, (m.step * 0.9 + m.seed * 4.0).sin() * 0.03 + self.wind.strength() * 0.05, 2.0, dt); m.step += dt; if self.rnd.chance(dt * 9.0) { self.pond.poke(m.x - c * 0.4, m.y - s * 0.4, 0.8, 0.03 * m.v); } self.movers[i] = m; }
    }
    /// an engine at each end and wagons between, joined by springs; the one in front pulls
    fn rail(&mut self, w: &mut World, dt: f64) {
        let l = RAIL.1 - RAIL.0; let t = &mut self.train; if t.wait > 0.0 { t.wait -= dt; } let head = if t.way > 0.0 { 0 } else { t.d.len() - 1 }; let left = if t.way > 0.0 { l - 3.0 - t.d[head] } else { t.d[head] - 3.0 }; let stop = (2.0 * 0.32 * left.max(0.0)).sqrt(); let want = if t.wait > 0.0 { 0.0 } else { stop.min(2.1) }; let n = t.d.len(); let mut f = vec![0.0; n]; f[head] += clamp((want * t.way - t.v[head]) * 3.0, -0.9, 0.9) * 2.6; for i in 1..n { let e = t.d[i - 1] - t.d[i] - 1.42; let k = e * 60.0 + (t.v[i - 1] - t.v[i]) * 7.0; f[i - 1] -= k; f[i] += k; } for i in 0..n { t.v[i] += (f[i] / if i == 0 || i == n - 1 { 2.6 } else { 1.0 } - t.v[i] * 0.04) * dt; } for i in 0..n { t.d[i] += t.v[i] * dt; } if left < 0.06 && t.wait <= 0.0 { t.way = -t.way; t.wait = 5.0; }
        let way = t.way; let (x, v) = (RAIL.0 + t.d[head], t.v[head].abs()); if v > 0.1 && self.rnd.chance(dt * 9.0) && w.seen_at(x, RAIL.2) > 0.5 { let z = w.deck(x, RAIL.2 + 0.5); self.puff([x + 0.3 * way, RAIL.2 + 0.5, z + 0.75], [0.0, 0.0, 0.7], Bit::Smoke, 3.0, 0.8); }
    }
    /// what, where, and which way it faces
    pub fn cars(&self) -> Vec<(u16, f64, f64, f64)> { let n = self.train.d.len() - 1; self.train.d.iter().enumerate().map(|(i, d)| (if i == 0 || i == n { LOCO } else { WAGON }, RAIL.0 + d, RAIL.2 + 0.5, if i == n { std::f64::consts::PI } else { 0.0 })).collect() }

    /// the engineer walks: legs push, ground rubs, walls and water stop
    pub fn walk(&mut self, w: &mut World, dt: f64, push: (f64, f64), solid: &dyn Fn(f64, f64) -> bool) {
        let me = &mut self.me; let (mut px, mut py) = push; if px != 0.0 || py != 0.0 { me.to = None; } else if let Some((x, y)) = me.to { let (dx, dy) = (x - me.x, y - me.y); let d = dx.hypot(dy); if d < 0.12 || me.stuck > 0.7 { me.to = None; me.stuck = 0.0; } else { let k = (d * 2.5).min(1.0); px = dx / d * k; py = dy / d * k; } }
        let l = px.hypot(py).max(1.0); const TOP: f64 = 0.92; let k = 1.0 - (-9.0 * dt).exp(); me.vx += (px / l * TOP - me.vx) * k; me.vy += (py / l * TOP - me.vy) * k; let (ox, oy) = (me.x, me.y); let block = |x: f64, y: f64, w: &mut World| { let wet = w.water(x, y); (wet > -0.05 && w.deck(x, y) < 0.7) || solid(x, y) }; let (nx, ny) = (me.x + me.vx * dt, me.y + me.vy * dt); let trapped = block(me.x, me.y, w); if trapped || !block(nx + me.vx.signum() * 0.12, me.y, w) { me.x = nx; } else { me.vx = 0.0; } if trapped || !block(me.x, ny + me.vy.signum() * 0.12, w) { me.y = ny; } else { me.vy = 0.0; }
        let v = (me.x - ox).hypot(me.y - oy) / dt.max(1e-6); if me.to.is_some() && v < 0.15 { me.stuck += dt; } else { me.stuck = 0.0; } if v > 0.05 { me.a = turn(me.a, me.vy.atan2(me.vx), 14.0, dt); me.step += dt * v * 9.0; } else { me.step = 0.0; } me.z = ease(me.z, w.deck(me.x, me.y), 16.0, dt);
    }
    pub fn picture(m: &Mover) -> (u16, usize, usize) { match m.what { Go::Walk => (m.s, facing(m.a, 8), if m.v > 0.03 { m.step as usize % 8 } else { 0 }), Go::Drive if m.s == BIKE => (m.s, facing(m.a, 8), m.step as usize % 8), _ => (m.s, facing(m.a, 8), 0) } }
    pub fn hit(&self) -> f64 { sat(self.pond.live as f64) }
}
pub fn light_on(s: u16) -> bool { matches!(s, LAMP) || spr::title(s).is_some() }
