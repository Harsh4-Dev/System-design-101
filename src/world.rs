//! One land without an edge, made from a seed. It is worked out in chunks as they come near: sea and rivers first, then
//! height, weather, towns and the roads between them, real monuments, and last every tree and tuft of grass.
//! The same seed always gives the same place, whatever order it is walked in.
use crate::spr::{self, *};
use crate::story::Land;
use crate::util::{cell, cell01, clamp, lerp, sat, smooth, Noise, Rng};
use std::cell::RefCell;
use std::collections::{HashMap, HashSet};
use std::rc::Rc;

/// tiles along one side of a chunk, and map points per tile
pub const CH: i32 = 16;
pub const RES: usize = 4;
pub const N: usize = CH as usize * RES;
const TOWN: f64 = 72.0;
const MARK: f64 = 84.0;
/// springs on a loose grid, land squares that know their rivers, and how wide a valley opens
const SPRING: f64 = 48.0;
const REACH: f64 = 32.0;
const VALE: f64 = 13.0;
const S2: f64 = std::f64::consts::SQRT_2;
/// the middle of the story's three towns, and the ground kept clear for the player to build on
pub const FOCI: [(f64, f64, f64); 3] = [(0.0, 0.0, 40.0), (48.0, -48.0, 30.0), (-48.0, 48.0, 30.0)];
pub const KEEP: [(f64, f64, f64, f64); 3] = [(-10.0, -13.0, 15.0, 6.0), (39.0, -55.0, 54.0, -44.0), (-54.0, 43.0, -39.0, 55.0)];
/// the great roads of the story, which are never broken by the sea
const WAYS: &[(f64, f64, f64, f64)] = &[(-12.0, 8.0, 66.0, 8.0), (66.0, 8.0, 66.0, -43.0), (66.0, -43.0, 40.0, -43.0), (-12.0, 8.0, -12.0, -18.0), (-12.0, -18.0, -66.0, -18.0), (-66.0, -18.0, -66.0, 42.0), (-66.0, 42.0, -40.0, 42.0), (26.0, 8.0, 26.0, -14.0), (58.0, -14.0, 66.0, -14.0)];
/// the strait bridge: from x, to x, at y
pub const GATE: (f64, f64, f64) = (26.0, 59.0, -14.0);
pub const RAIL: (f64, f64, f64) = (-27.0, 62.0, 14.0);

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Thing { pub s: u16, pub x: f64, pub y: f64, pub z: f64, pub size: f64, pub flip: bool, pub seed: f64, pub foot: (u8, u8), pub dir: u8 }
impl Thing { pub fn small(&self) -> bool { spr::small(self.s) } }
/// a stretch of road along one axis
#[derive(Clone, Copy, Debug)]
pub struct Seg { pub a: (f64, f64), pub b: (f64, f64), pub w: f64 }
impl Seg {
    fn new(x0: f64, y0: f64, x1: f64, y1: f64, w: f64) -> Seg { Seg { a: (x0, y0), b: (x1, y1), w } }
    pub fn len(&self) -> f64 { (self.b.0 - self.a.0).hypot(self.b.1 - self.a.1) }
    pub fn at(&self, d: f64) -> (f64, f64) { let t = d / self.len().max(1e-6); (lerp(self.a.0, self.b.0, t), lerp(self.a.1, self.b.1, t)) }
    fn dist(&self, x: f64, y: f64) -> f64 { let (dx, dy) = (self.b.0 - self.a.0, self.b.1 - self.a.1); let t = sat(((x - self.a.0) * dx + (y - self.a.1) * dy) / (dx * dx + dy * dy).max(1e-9)); (x - self.a.0 - t * dx).hypot(y - self.a.1 - t * dy) }
}
/// ground made level for something built on it
#[derive(Clone, Copy, Debug)]
struct Pad { x: f64, y: f64, r: f64, soft: f64, z: f64, isle: bool }
/// ground laid out by hand: a pool, paving, a lawn
#[derive(Clone, Copy, PartialEq, Debug)]
enum Lay { Pool, Pave, Lawn }
#[derive(Clone, Copy, Debug)]
struct Plot { x0: f64, y0: f64, x1: f64, y1: f64, lay: Lay }
impl Plot { fn inside(&self, x: f64, y: f64) -> f64 { (x - self.x0).min(self.x1 - x).min(y - self.y0).min(self.y1 - y) } }
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Place { Hamlet, Village, Town, City, Home, East, West }
#[derive(Debug)]
pub struct Settle { pub x: f64, pub y: f64, pub r: f64, pub kind: Place, pub roads: Vec<Seg>, things: Vec<Thing>, pads: Vec<Pad>, fields: Vec<(f64, f64, f64, f64)>, plots: Vec<Plot>, pub poles: Vec<Vec<(f64, f64)>> }
#[derive(Debug, Default)]
pub struct Link { pub roads: Vec<Seg>, things: Vec<Thing>, pads: Vec<Pad>, pub decks: Vec<(f64, f64, f64, f64, f64)> }
#[derive(Debug)]
pub struct Wonder { pub s: u16, pub x: f64, pub y: f64, things: Vec<Thing>, pads: Vec<Pad>, plots: Vec<Plot> }
#[derive(Clone, Copy, Default, Debug)]
pub struct Ground { pub water: f64, pub sea: f64, pub h: f64, pub warm: f64, pub wet: f64, pub mount: f64 }

pub struct Chunk { pub cx: i32, pub cy: i32, pub a: Vec<u8>, pub b: Vec<u8>, pub h: Vec<f32>, pub things: Vec<Thing>, pub roads: Vec<Seg>, water: Vec<f32>, road: Vec<f32>, pub lights: Vec<[f64; 4]> }

type Streams = (HashMap<(i32, i32), Option<Rc<Vec<[f64; 3]>>>>, HashMap<(i32, i32), Rc<Vec<[f64; 6]>>>);
pub struct World {
    pub seed: (u32, u32, u32), sh: [f64; 6], towns: HashMap<(i32, i32), Option<Rc<Settle>>>, links: HashMap<(i32, i32, bool), Option<Rc<Link>>>, wonders: HashMap<(i32, i32), Option<Rc<Wonder>>>, fixed: Rc<Link>, marks: Vec<Rc<Wonder>>, pub chunks: HashMap<(i32, i32), Rc<Chunk>>,
    streams: RefCell<Streams>, taken: HashSet<(i32, i32)>, pub stale: Vec<(i32, i32)>, pub discs: Vec<Disc>, pub seen: HashMap<(i32, i32), Box<[u8; 256]>>, pub fresh: HashSet<(i32, i32)>,
}
/// a spreading wash that paints the land in
#[derive(Clone, Copy, Debug)]
pub struct Disc { pub x: f64, pub y: f64, pub r: f64, pub to: f64 }

fn tile(v: f64) -> i32 { v.floor() as i32 }
pub fn chunk_of(x: f64, y: f64) -> (i32, i32) { (tile(x).div_euclid(CH), tile(y).div_euclid(CH)) }
/// the tiles a footprint covers
pub fn cover(x: f64, y: f64, f: (i32, i32)) -> impl Iterator<Item = (i32, i32)> { let (a, b) = ((x - f.0 as f64 / 2.0 + 0.01).floor() as i32, (y - f.1 as f64 / 2.0 + 0.01).floor() as i32); (0..f.0).flat_map(move |i| (0..f.1).map(move |j| (a + i, b + j))) }
fn in_keep(x: f64, y: f64, m: f64) -> bool { KEEP.iter().any(|k| x > k.0 - m && x < k.2 + m && y > k.1 - m && y < k.3 + m) }
/// the garden squares of a clear ground: how far inside the nearest lawn, and which lawn it is. Machines take their place later
fn garden(x: f64, y: f64) -> Option<(f64, f64, f64, i32, i32)> {
    let (n, q) = KEEP.iter().enumerate().find(|(_, q)| x > q.0 && x < q.2 && y > q.1 && y < q.3)?; let (ox, oy) = if n == 0 { (9.0, -3.0) } else { ((q.0 + q.2) / 2.0, (q.1 + q.3) / 2.0) }; let (i, j) = (((x - ox) / 4.0).round(), ((y - oy) / 4.0).round()); let (cx, cy) = (ox + i * 4.0, oy + j * 4.0); if cx - 1.7 < q.0 || cx + 1.7 > q.2 || cy - 1.7 < q.1 || cy + 1.7 > q.3 { return None; }
    let (dx, dy) = (x - cx, y - cy); let (ax, ay) = (dx.abs() - 1.0, dy.abs() - 1.0); Some((0.52 - ax.max(0.0).hypot(ay.max(0.0)) - ax.max(ay).min(0.0), dx, dy, i as i32 + n as i32 * 40, j as i32))
}
/// the lawn a spot is on: how far inside its edge, and how far from its middle
pub fn lawn(x: f64, y: f64) -> Option<(f64, f64, f64)> { garden(x, y).map(|g| (g.0, g.1, g.2)) }
fn focus(x: f64, y: f64) -> f64 { FOCI.iter().map(|f| (x - f.0).hypot(y - f.1) - (f.2 - 30.0)).fold(1e9, f64::min) }
/// a house may not stand in front of the building ground so tall that it hides it
fn hides(x: f64, y: f64, tall: f64) -> bool { KEEP.iter().any(|k| { let (u, v) = (x - y, x + y); let (u0, u1, v0, v1) = (k.0 - k.3, k.2 - k.1, k.0 + k.1, k.2 + k.3); u > u0 - 3.0 && u < u1 + 3.0 && v > v0 && v < v1 + tall * 2.45 - 1.0 }) }

struct Lot { occ: HashSet<(i32, i32)>, things: Vec<Thing>, roads: Vec<Seg>, r: Rng }
impl Lot {
    fn road(&self, x: f64, y: f64) -> f64 { self.roads.iter().map(|s| s.dist(x, y) - s.w).fold(9.0, f64::min) }
    fn fits(&self, w: &World, x: f64, y: f64, f: (i32, i32), gap: f64) -> bool { cover(x, y, f).all(|(i, j)| { let (a, b) = (i as f64 + 0.5, j as f64 + 0.5); !self.occ.contains(&(i, j)) && self.road(a, b) > gap && !in_keep(a, b, 0.6) && w.base(a, b).water < -0.9 }) }
    fn put(&mut self, s: u16, x: f64, y: f64, f: (i32, i32), size: f64, flip: bool) { self.occ.extend(cover(x, y, f)); let seed = self.r.next(); self.things.push(Thing { s, x, y, z: 0.0, size, flip, seed, foot: (f.0 as u8, f.1 as u8), dir: 0 }); }
    /// try to stand something here; footprints turn when the picture is mirrored
    fn try_put(&mut self, w: &World, s: u16, x: f64, y: f64, f: (i32, i32), flip: bool, gap: f64) -> bool { let g = if flip { (f.1, f.0) } else { f }; let (x, y) = crate::story::snap(x, y, g); if !self.fits(w, x, y, g, gap) { return false; } self.put(s, x, y, g, 1.0, flip); true }
    fn near(&mut self, w: &World, s: u16, x: f64, y: f64, f: (i32, i32), reach: f64, tries: usize) -> Option<(f64, f64)> { for i in 0..tries { let q = reach * i as f64 / tries as f64; let (dx, dy) = (self.r.range(-q, q), self.r.range(-q, q)); let flip = self.r.chance(0.5); if self.try_put(w, s, x + dx, y + dy, f, flip, 0.05) { let t = self.things.last().unwrap(); return Some((t.x, t.y)); } } None }
}

impl World {
    pub fn new(land: u32, town: u32, green: u32) -> World {
        let mut r = Rng::new(land); let sh = [r.range(0.0, 6.28), r.range(0.0, 6.28), r.range(0.0, 6.28), r.range(18.6, 20.6), r.range(0.6, 1.4), r.range(0.0, 900.0)];
        let mut w = World { seed: (land, town, green), sh, towns: HashMap::new(), links: HashMap::new(), wonders: HashMap::new(), fixed: Rc::new(Link::default()), marks: vec![], chunks: HashMap::new(), streams: RefCell::default(), taken: HashSet::new(), stale: vec![], discs: vec![], seen: HashMap::new(), fresh: HashSet::new() };
        w.fixed = Rc::new(w.great_roads()); w.marks = w.near_wonders(); w
    }
    /// the same painted land and the same machines on a new seed
    pub fn reseed(&mut self, land: u32, town: u32, green: u32) { let (t, d, s) = (std::mem::take(&mut self.taken), std::mem::take(&mut self.discs), std::mem::take(&mut self.seen)); *self = World::new(land, town, green); self.taken = t; self.discs = d; self.seen = s; self.fresh = self.seen.keys().copied().collect(); }
    fn noise(&self, k: u32) -> Noise { Noise(self.seed.0.wrapping_mul(31).wrapping_add(k * 0x9e37)) }

    // ---- the lie of the land
    fn river_x(&self, y: f64) -> f64 { (self.sh[3] + ((y * 0.17 + self.sh[0]).sin() * 1.5 + (y * 0.07 + self.sh[1]).sin() * 1.4) * self.sh[4]).max(18.4) }
    /// how far out to sea a point lies on the wide scale: below 0 on land. Coasts get their bays from `coast`
    fn shelf(&self, x: f64, y: f64) -> f64 {
        let (u, v, o) = ((x - y) / S2, (x + y) / S2, self.sh[5]); let far = x.hypot(y); let mut c = self.noise(1).fbm(x / 170.0 + o, y / 170.0, 3) * 1.1 + 0.16; let near = smooth(170.0, 105.0, far); if near > 0.0 { c = lerp(c, c.max(0.32), near); } let mut sea = -c * 80.0;
        // two long gulfs, one each side of the first town, open to the ocean at opposite ends. They wind, narrow and open again
        for (side, k) in [(1.0, 3), (-1.0, 4)] { let (p, q) = (u * side, v * side); if !(4.0..140.0).contains(&p) { continue; } let n = self.noise(k); let open = clamp((-34.0 - q) * 0.3, 0.0, 22.0); let free = smooth(-12.0, -46.0, q) + smooth(20.0, 44.0, q) * 0.5; let mid = 40.0 + open + n.at(q / 21.0, 3.0) * 3.6 + n.at(q / 37.0, 17.0) * 13.0 * free + n.at(q / 74.0, 51.0) * 26.0 * smooth(44.0, 100.0, q.abs()); let half = 12.5 * smooth(45.0, 26.0, q) - 3.0 * smooth(26.0, 45.0, q) + open + n.at(q / 25.0, 31.0) * (2.0 + 7.0 * free); sea = sea.max(half - (p - mid).abs()); } sea
    }
    fn coast(&self, x: f64, y: f64) -> f64 {
        let n = self.noise(2); let bays = n.fbm(x / 33.0 + 7.0, y / 33.0, 2); let rough = n.fbm(x / 13.0, y / 13.0, 3); let foc = focus(x, y); let calm = smooth(26.0, 46.0, foc); let mut sea = self.shelf(x, y); let shore = smooth(34.0, 6.0, sea.abs()); sea += (bays * (4.0 + 17.0 * calm) + n.fbm(x / 71.0 + 20.0, y / 71.0, 2) * 20.0 * smooth(40.0, 80.0, foc)) * shore + rough * 3.4;
        // islets and skerries off the shore
        if sea > 1.2 && (y - GATE.2).abs() > 5.0 { let q = self.noise(13); let i = q.fbm(x / 23.0, y / 23.0, 4) + q.at(x / 88.0 + 30.0, y / 88.0) * 0.55 - 0.44 - 0.10 * smooth(1.0, 6.0, sea) * smooth(12.0, 6.0, sea) - 0.012 * (sea - 10.0).max(0.0) - 0.25 * smooth(44.0, 34.0, foc); sea = sea.min(-i * 40.0); }
        let far = x.hypot(y); if far < 170.0 { let wide = |w: &(f64, f64, f64, f64)| if w.0.abs().min(w.2.abs()) > 25.0 && w.0 == w.2 || w.1 == w.3 && (w.0 - w.2).abs() > 40.0 { 6.4 } else { 3.4 }; let d = WAYS.iter().map(|w| Seg::new(w.0, w.1, w.2, w.3, 0.0).dist(x, y) - wide(w)).fold(9.0, f64::min) - if (y - GATE.2).abs() < 2.5 { 0.0 } else { n.at(x / 8.0 + 3.0, y / 8.0).max(0.0) * 6.0 * smooth(2.5, 7.0, (y - GATE.2).abs()) }; if d < 0.6 { sea = sea.min((d - 0.2 + rough * 1.4).min(-0.9 * smooth(0.0, -1.5, d))); } for f in FOCI { let q = f.2 - 6.0 - (x - f.0).hypot(y - f.1) + rough * 9.0 + bays * 5.0; if q > 0.0 { sea = sea.min(-(q * 0.6).min(4.0)); } } }
        sea
    }
    /// which way water runs: down to the sea, never through a town of the story
    fn fall(&self, x: f64, y: f64) -> f64 { -self.shelf(x, y).max(-140.0) + self.noise(14).fbm(x / 95.0, y / 95.0, 2) * 15.0 + 70.0 * smooth(74.0, 40.0, focus(x, y)) }
    /// one river from its spring to the sea, or to a lake if the land holds it back. Rivers keep to the valleys, so they meet
    fn trace(&self, i: i32, j: i32) -> Option<Rc<Vec<[f64; 3]>>> {
        let mut r = Rng::new(cell(self.seed.0 ^ 0x51f7, i, j)); if !r.chance(0.8) { return None; } let (mut x, mut y) = ((i as f64 + r.range(0.1, 0.9)) * SPRING, (j as f64 + r.range(0.1, 0.9)) * SPRING); if self.shelf(x, y) > -9.0 || focus(x, y) < 62.0 { return None; } let v = self.noise(6); let val = |x: f64, y: f64| v.fbm(x / 74.0, y / 74.0, 2); let mut p: Vec<[f64; 3]> = vec![[x, y, 0.3]]; let (mut dx, mut dy) = (0.0f64, 0.0f64); let mut low = (f64::MAX, 0); let mut lake = 0.0; const H: f64 = 2.0;
        for k in 0..190 {
            let f = self.fall(x, y); if f < low.0 - 0.4 { low = (f, k); } if k - low.1 > 40 { p.truncate(low.1 + 3); lake = r.range(4.0, 7.5); break; } let (gx, gy) = ((self.fall(x + H, y) - f) / H, (self.fall(x, y + H) - f) / H); let g = gx.hypot(gy).max(1e-4); let (gx, gy) = (-gx / g, -gy / g); let n = val(x, y); let (nx, ny) = ((val(x + H, y) - n) / H, (val(x, y + H) - n) / H); let q = nx.hypot(ny).max(2e-3); let (nx, ny) = (nx / q, ny / q); let off = clamp(n / q / 7.0, -1.0, 1.0); let side = if -ny * gx + nx * gy > 0.0 { 1.0 } else { -1.0 };
            let (tx, ty) = (-ny * side * 1.1 - nx * off * 0.9 + gx * 0.95, nx * side * 1.1 - ny * off * 0.9 + gy * 0.95); let turn = (k as f64 * 0.42 + i as f64).sin() * 0.75 + (k as f64 * 0.17 + j as f64).sin() * 0.35; let (tx, ty) = (tx * turn.cos() - ty * turn.sin(), tx * turn.sin() + ty * turn.cos()); let l = tx.hypot(ty).max(1e-4); dx = lerp(tx / l, dx, 0.45); dy = lerp(ty / l, dy, 0.45); let l = dx.hypot(dy).max(1e-4); x += dx / l * 1.7; y += dy / l * 1.7; let foc = focus(x, y); if foc < 50.0 { p.truncate(p.len().saturating_sub(4)); lake = r.range(3.0, 6.0); break; } let wide = 0.34 + (k as f64 * 0.015).min(2.3); p.push([x, y, wide]); if self.shelf(x, y) > 5.0 { break; } if k == 189 { lake = r.range(3.0, 5.0); }
        }
        if p.len() < if lake > 0.0 { 34 } else { 16 } { return None; } if lake > 0.0 { let e = p[p.len() - 1]; if self.shelf(e[0], e[1]) < 2.0 { p.push([e[0] + 0.1, e[1], -lake]); } } Some(Rc::new(p))
    }
    /// every reach of river that touches a square of land
    fn reaches(&self, x: f64, y: f64) -> Rc<Vec<[f64; 6]>> {
        let k = ((x / REACH).floor() as i32, (y / REACH).floor() as i32); if let Some(v) = self.streams.borrow().1.get(&k) { return v.clone(); } let (x0, y0) = (k.0 as f64 * REACH - VALE, k.1 as f64 * REACH - VALE); let (x1, y1) = (x0 + REACH + VALE * 2.0, y0 + REACH + VALE * 2.0); let c = ((x / SPRING).floor() as i32, (y / SPRING).floor() as i32); let mut o = vec![]; const R: i32 = 6;
        for i in -R..=R { for j in -R..=R { let q = (c.0 + i, c.1 + j); let t = { let s = self.streams.borrow(); s.0.get(&q).cloned() }; let t = t.unwrap_or_else(|| { let t = self.trace(q.0, q.1); self.streams.borrow_mut().0.insert(q, t.clone()); t }); if let Some(t) = t { for w in t.windows(2) { let (a, b) = (w[0], w[1]); if a[0].min(b[0]) < x1 && a[0].max(b[0]) > x0 && a[1].min(b[1]) < y1 && a[1].max(b[1]) > y0 { o.push([a[0], a[1], b[0], b[1], a[2], b[2]]); } } } } }
        let o = Rc::new(o); self.streams.borrow_mut().1.insert(k, o.clone()); o
    }
    /// how deep in a river, in tiles: above 0 in the water
    fn stream(&self, x: f64, y: f64) -> f64 { let mut best = -VALE; for s in self.reaches(x, y).iter() { let (dx, dy) = (s[2] - s[0], s[3] - s[1]); let t = sat(((x - s[0]) * dx + (y - s[1]) * dy) / (dx * dx + dy * dy).max(1e-6)); let d = (x - s[0] - t * dx).hypot(y - s[1] - t * dy); let w = if s[5] < 0.0 { let n = self.noise(15); -s[5] * (1.0 + n.fbm(x / 11.0, y / 11.0, 3) * 2.2) } else { lerp(s[4], s[5], t) }; best = best.max(w - d); } best }
    /// the ground before anyone built on it
    pub fn base(&self, x: f64, y: f64) -> Ground {
        let (u, v, o) = ((x - y) / S2, (x + y) / S2, self.sh[5]); let far = x.hypot(y); let foc = focus(x, y); let rough = self.noise(2).fbm(x / 13.0, y / 13.0, 3); let sea = self.coast(x, y); let clear = (-1.0f64 - self.noise(16).at(x / 5.0, y / 5.0) * 0.5).min(0.0);
        // rivers: the brook of the first town, and wild ones that run from their springs to the sea
        let mut river = -VALE; if y < 62.0 && y > -60.0 && far < 90.0 { let b = 1.0 + smooth(20.0, -20.0, y) * 0.55 + rough * 0.35 - (x - self.river_x(y)).abs() * 0.95 - (y - 40.0).max(0.0) * 1.5; let (px, py) = (x - self.river_x(42.0) - 1.0, y - 46.0); let pond = 6.4 + rough * 5.0 - px.hypot(py * 1.25); river = river.max(b).max(pond); }
        let chain = { let q = self.noise(5); let (a, b) = (q.fbm(x / 60.0, y / 60.0, 2) * 0.16, q.fbm(x / 205.0 + 60.0, y / 205.0 - o, 2)); smooth(0.115, 0.03, (b + a).abs()) * smooth(-0.35, 0.05, q.at(x / 150.0 + 7.0, y / 150.0)) }; let mount = smooth(0.12, 0.42, self.noise(5).fbm(x / 120.0 - o, y / 120.0, 3) + 0.05).max(chain) * smooth(30.0, 66.0, foc); if foc > 48.0 { river = river.max(self.stream(x, y) + rough * 0.45); let l = self.noise(7).fbm(x / 53.0 + rough * 0.12, y / 31.0 + o, 4) - 0.50; let l = l * 46.0 + rough * 2.4 - 9.0 * smooth(74.0, 56.0, foc) - 6.0 * mount; river = river.max(l); } let _ = clear;
        let water = sea.max(river); let vale = smooth(-0.5, VALE - 1.0, -river);
        let warm = lerp(clamp(self.noise(8).fbm(x / 260.0, y / 260.0 - o, 2) * 1.7 - v * 0.0004 - u * 0.0016, -1.0, 1.0), if u < -30.0 { 0.3 } else { 0.04 }, smooth(60.0, 30.0, foc)); let wet = clamp(lerp(clamp(self.noise(9).fbm(x / 190.0 + 40.0, y / 190.0, 3) * 1.6, -1.0, 1.0), 0.12, smooth(60.0, 30.0, foc)) + 0.35 * smooth(7.0, 0.0, -river), -1.0, 1.0);
        let h = if water > 0.0 { -0.05 - (water * 0.3).min(2.4) } else {
            let inland = smooth(0.0, 9.0, -water); let away = smooth(18.0, 44.0, foc); let n = self.noise(10); let hilly = smooth(-0.4, 0.4, n.at(x / 85.0, y / 85.0)) * away; let (wx, wy) = (n.fbm(x / 38.0, y / 38.0, 2) * 13.0, n.fbm(x / 38.0 + 50.0, y / 38.0, 2) * 13.0);
            // rolling downs, long and smooth, with combes between them; bluffs where they meet the sea
            let roll = sat(self.noise(11).fbm((x + wx) / 31.0, (y + wy) / 31.0, 3) * 0.9 + 0.42); let bluff = smooth(0.05, 0.4, n.at(x / 41.0 + 9.0, y / 41.0)) * away; let mut h = 0.14 * smooth(0.0, 1.4, -water) + roll * roll * (3.0 - 2.0 * roll) * 2.5 * hilly * lerp(inland, 1.0, 0.25 * bluff) * (0.2 + 0.8 * vale); h += 0.75 * bluff * smooth(0.5, 1.7, -water) * smooth(9.0, 3.0, -sea) * smooth(0.0, 4.0, -river);
            // dry high country breaks into flat-topped steps
            let mesa = smooth(0.24, 0.36, warm) * smooth(0.02, -0.12, wet) * (1.0 - mount) * away; if mesa > 0.0 { let t = sat(self.noise(17).fbm((x + wx * 0.5) / 27.0, (y + wy * 0.5) / 27.0, 3) * 1.5 + 0.05); let k = t * 3.0; let st = (k.floor() + smooth(0.62, 0.9, k.fract())) * 0.95; h = lerp(h, 0.2 + st, mesa * inland * vale); }
            // mountains: warped ridges with spurs, cut by the valleys of their rivers
            if mount > 0.01 { let r = self.noise(12).ridge((x + wx) / 52.0, (y + wy) / 52.0, 5); let spur = self.noise(18).ridge((x - wy) / 17.0, (y + wx) / 17.0, 3); let m = r * r * (10.5 + 3.2 * (spur - 0.5) * smooth(0.25, 0.7, r)); h += m * mount * inland * (0.06 + 0.94 * vale * vale); } h.min(0.3 + (foc - 24.0).max(0.0) * 0.2)
        };
        Ground { water, sea, h, warm, wet, mount }
    }
    fn town_key(x: f64, y: f64) -> (i32, i32) { ((x / TOWN + 0.5).floor() as i32, (y / TOWN + 0.5).floor() as i32) }
    fn towns_near(&mut self, x: f64, y: f64) -> Vec<Rc<Settle>> { let k = Self::town_key(x, y); let mut v = vec![]; for i in -1..=1 { for j in -1..=1 { if let Some(t) = self.town(k.0 + i, k.1 + j) { v.push(t); } } } v }
    fn links_near(&mut self, x: f64, y: f64) -> Vec<Rc<Link>> { let k = Self::town_key(x, y); let mut v = vec![self.fixed.clone()]; for i in -1..=1 { for j in -1..=1 { for right in [true, false] { if let Some(l) = self.link(k.0 + i, k.1 + j, right) { v.push(l); } } } } v }

    // ---- where people live
    pub fn town(&mut self, i: i32, j: i32) -> Option<Rc<Settle>> { if let Some(t) = self.towns.get(&(i, j)) { return t.clone(); } let t = self.settle(i, j).map(Rc::new); self.towns.insert((i, j), t.clone()); t }
    fn settle(&self, i: i32, j: i32) -> Option<Settle> {
        let s = cell(self.seed.1, i, j); let mut r = Rng::new(s ^ 0x51ed); match (i, j) { (0, 0) => return Some(self.first_town(r)), (1, -1) => return Some(self.east(r)), (-1, 1) => return Some(self.west(r)), _ => {} }
        let mut found = None; for _ in 0..7 { let (x, y) = (((i as f64 + r.range(-0.34, 0.34)) * TOWN).round(), ((j as f64 + r.range(-0.34, 0.34)) * TOWN).round()); let g = self.base(x, y); if g.water < -4.0 && g.mount < 0.35 && focus(x, y) > 52.0 && (0..8).all(|k| { let a = k as f64 * 0.785; self.base(x + a.cos() * 5.0, y + a.sin() * 5.0).water < -1.0 }) { found = Some((x, y, g)); break; } }
        let (x, y, g) = found?; let q = r.next(); if q > 0.86 { return None; } let kind = if q < 0.13 { Place::City } else if q < 0.36 { Place::Town } else if q < 0.66 { Place::Village } else { Place::Hamlet }; let rad = match kind { Place::City => 19.0, Place::Town => 15.0, Place::Village => 11.0, _ => 7.0 } + r.range(-1.0, 2.0);
        let mut lot = Lot { occ: HashSet::new(), things: vec![], roads: vec![], r }; let wide = if kind == Place::City { 0.72 } else { 0.5 }; lot.roads.push(Seg::new(x - rad, y, x + rad, y, wide)); lot.roads.push(Seg::new(x, y - rad, x, y + rad, wide));
        let mut parks: Vec<Plot> = vec![]; if kind == Place::City { let mut at = [[0.0f64; 5]; 2]; for ax in &mut at { for k in [-1.0, 1.0] { let mut d = 0.0; for m in 0..2usize { d += lot.r.range(5.6, 9.4).round(); ax[(2.0 + k * (m as f64 + 1.0)) as usize] = k * d; } } }
            for (n, ax) in at.iter().enumerate() { for (q, d) in ax.iter().enumerate() { if q == 2 || d.abs() > rad { continue; } let e = (rad * rad - d * d).max(16.0).sqrt(); let (lo, hi) = (-(e * lot.r.range(0.6, 1.05)).round(), (e * lot.r.range(0.6, 1.05)).round()); let w = if lot.r.chance(0.3) { 0.6 } else { 0.46 }; lot.roads.push(if n == 0 { Seg::new(x + lo, y + d, x + hi, y + d, w) } else { Seg::new(x + d, y + lo, x + d, y + hi, w) }); } }
            let (sx, sy) = (if lot.r.chance(0.5) { 2usize } else { 1 }, if lot.r.chance(0.5) { 2usize } else { 1 }); parks.push(Plot { x0: x + at[1][sx] + 0.8, y0: y + at[0][sy] + 0.8, x1: x + at[1][sx + 1] - 0.8, y1: y + at[0][sy + 1] - 0.8, lay: Lay::Lawn }); } else { let n = match kind { Place::Town => 4, Place::Village => 2, _ => 0 }; for _ in 0..n { let d = (lot.r.range(0.4, 0.9) * rad).round() * if lot.r.chance(0.5) { 1.0 } else { -1.0 }; let e = (lot.r.range(0.4, 0.8) * rad).round(); let o = if lot.r.chance(0.5) { 0.0 } else { e }; if lot.r.chance(0.5) { lot.roads.push(Seg::new(x - e + o, y + d, x + e, y + d, 0.42)); lot.roads.push(Seg::new(x + o, y, x + o, y + d, 0.42)); } else { lot.roads.push(Seg::new(x + d, y - e + o, x + d, y + e, 0.42)); lot.roads.push(Seg::new(x, y + o, x + d, y + o, 0.42)); } } }
        self.park(&mut lot, &mut parks, g.warm > 0.24); let mut t = self.build(lot, x, y, rad, kind, g); t.plots = parks; Some(t)
    }
    /// a park: a pond, a cross of paths, big trees round the edge
    fn park(&self, lot: &mut Lot, parks: &mut Vec<Plot>, hot: bool) {
        for p in parks.clone() { let (w, h) = (p.x1 - p.x0, p.y1 - p.y0); if w < 3.0 || h < 3.0 || !self.dry(&p) { parks.clear(); return; } let (cx, cy) = ((p.x0 + p.x1) / 2.0, (p.y0 + p.y1) / 2.0); parks.push(Plot { x0: cx - 0.35, x1: cx + 0.35, lay: Lay::Pave, ..p }); parks.push(Plot { y0: cy - 0.35, y1: cy + 0.35, lay: Lay::Pave, ..p }); parks.push(Plot { x0: cx - w * 0.2, y0: cy - h * 0.2, x1: cx + w * 0.2, y1: cy + h * 0.2, lay: Lay::Pool });
            for i in tile(p.x0)..=tile(p.x1) { for j in tile(p.y0)..=tile(p.y1) { let (a, b) = (i as f64 + 0.5, j as f64 + 0.5); lot.occ.insert((i, j)); let e = p.inside(a, b); if e < 0.2 || (a - cx).abs() < 0.75 || (b - cy).abs() < 0.75 || (a - cx).abs() < w * 0.2 + 0.5 && (b - cy).abs() < h * 0.2 + 0.5 { continue; } let q = lot.r.next(); let s = if e < 1.3 { if q < 0.8 { if hot { PALM } else { OAK2 } } else { continue } } else if q < 0.3 { CHERRY } else if q < 0.5 { FLOWERS } else if q < 0.62 { BUSH } else { continue }; let seed = lot.r.next(); lot.things.push(Thing { s, x: a, y: b, z: 0.0, size: 0.86, flip: seed > 0.5, seed, foot: (1, 1), dir: 0 }); } } }
    }
    fn dry(&self, p: &Plot) -> bool { [(p.x0, p.y0), (p.x1, p.y1), (p.x0, p.y1), (p.x1, p.y0)].iter().all(|q| self.base(q.0, q.1).water < -0.9) }
    /// fill a town: its middle first, then houses along the streets, then yards, lamps and fields
    fn build(&self, mut lot: Lot, x: f64, y: f64, rad: f64, kind: Place, g: Ground) -> Settle {
        let hot = g.warm > 0.24; let story = matches!(kind, Place::Home | Place::East | Place::West); let mut fields = vec![];
        if !story { // streets stop at the shore
            lot.roads = lot.roads.iter().flat_map(|q| { let mut v = vec![]; let mut from = None; let mut d = 0.0; let l = q.len(); while d <= l { let (a, b) = q.at(d); let dry = self.base(a, b).water < -0.7; if dry && from.is_none() { from = Some(d); } if let (true, Some(f)) = (!dry || d + 0.5 > l, from) { if d - f > 3.0 { let (a, b) = (q.at(f), q.at(d - if dry { 0.0 } else { 0.5 })); v.push(Seg::new(a.0, a.1, b.0, b.1, q.w)); } from = None; } d += 0.5; } v }).collect();
        }
        if !story {
            let mid: &[(u16, (i32, i32))] = match kind { Place::City => &[(STATUE, (1, 1)), (CLOCK, (2, 2)), (FOUNTAIN, (2, 2)), (OFFICE, (2, 2)), (CHURCH, (3, 3))], Place::Town => &[(CLOCK, (2, 2)), (CHURCH, (3, 3)), (FOUNTAIN, (2, 2)), (STALL, (1, 1)), (STALL, (1, 1))], Place::Village => &[(CHURCH, (3, 3)), (WELL, (1, 1)), (STALL, (1, 1))], _ => &[(WELL, (1, 1))] };
            for (s, f) in mid { let (a, b) = (lot.r.range(1.5, 3.5) * if lot.r.chance(0.5) { 1.0 } else { -1.0 }, lot.r.range(1.5, 3.5) * if lot.r.chance(0.5) { 1.0 } else { -1.0 }); lot.near(self, *s, x + a, y + b, *f, 7.0, 30); }
            if kind == Place::Town && lot.r.chance(0.4) { lot.near(self, ARCADE, x + 7.0, y - 7.0, (6, 6), 8.0, 24); }
        }
        let homes: &[u16] = if hot { &[HOME5, HOME5, HOME, HOME2] } else if g.wet > 0.2 { &[HOME3, HOME4, HOME, HOME2, HOME3] } else { &[HOME, HOME2, HOME3, HOME5, HOME4] }; let tall: &[(u16, (i32, i32))] = &[(DECO, (3, 3)), (GLASS, (3, 3)), (FLATS, (3, 2)), (OFFICE, (2, 2)), (OFFICE, (2, 2)), (FLATS, (3, 2))]; let dense = match kind { Place::City => 0.97, Place::Town | Place::East => 0.86, Place::Hamlet => 0.55, _ => 0.72 };
        for q in 0..lot.roads.len() {
            let s = lot.roads[q]; let along = s.a.1 == s.b.1; let l = s.len(); let mut d = 1.6;
            while d < l - 0.6 {
                let (px, py) = s.at(d); let core = 1.0 - sat((px - x).hypot(py - y) / rad); let mut step = 2.2 + lot.r.next() * if kind == Place::City { 0.3 } else { 1.5 };
                for side in [-1.0, 1.0] {
                    if !lot.r.chance(dense) { continue; } let city = kind == Place::City || kind == Place::East; let (sp, f) = if city && lot.r.next() < 0.35 + core * 0.7 { tall[lot.r.below(tall.len())] } else if lot.r.chance(if kind == Place::Hamlet { 0.0 } else { 0.18 }) { (SHOP, (2, 2)) } else { (homes[lot.r.below(homes.len())], (2, 2)) };
                    let high = match sp { DECO => 9.0, GLASS => 8.0, FLATS => 5.0, OFFICE => 4.2, _ => 2.4 }; let off = s.w + 0.62 + f.1.max(f.0) as f64 / 2.0; let (hx, hy) = if along { (px, py + side * off) } else { (px + side * off, py) }; if story && hides(hx, hy, high) { if high < 3.0 || !lot.r.chance(0.8) { continue; } lot.try_put(self, homes[0], hx, hy, (2, 2), !along, 0.1); continue; }
                    if lot.try_put(self, sp, hx, hy, f, !along, 0.1) { step = step.max(f.0 as f64 + 0.15); }
                }
                d += step;
            }
        }
        if story || kind != Place::Hamlet { let every = if kind == Place::City { 3.5 } else { 4.6 }; for q in 0..lot.roads.len() { let s = lot.roads[q]; let along = s.a.1 == s.b.1; let mut d = 1.0; let mut side = 1.0; while d < s.len() { let (px, py) = s.at(d); let o = s.w + 0.3; let (a, b) = if along { (px, py + side * o) } else { (px + side * o, py) }; let k = (tile(a), tile(b)); if !lot.occ.contains(&k) && lot.road(a, b) > 0.12 && !in_keep(a, b, 0.0) && self.base(a, b).water < -0.6 { let q = lot.r.next(); let sp = if q < 0.12 { BENCH } else if q < 0.46 { if hot { PALM } else { [CHERRY, BIRCH, OAK2, CYPRESS][(x.abs() as usize + y.abs() as usize) % 4] } } else { LAMP }; let flip = !along; let seed = lot.r.next(); lot.things.push(Thing { s: sp, x: a, y: b, z: 0.0, size: if matches!(sp, LAMP | BENCH) { 1.0 } else { 0.66 }, flip, seed, foot: (1, 1), dir: 0 }); lot.occ.insert(k); } d += every; side = -side; } } }
        if matches!(kind, Place::Hamlet | Place::Village | Place::Home | Place::West) {
            let n = match kind { Place::Hamlet => 3, Place::Home => 3, _ => 4 }; let crop = if g.warm > 0.12 && g.wet > 0.05 || kind == Place::West { RICE } else { WHEAT }; let shade = if hot { PALM } else { OAK };
            // fields lie together in a quilt: strips of corn, orchards, flowers and grass, with hedges and lone trees between them
            let good = |lot: &Lot, i: i32, j: i32| { let (a, b) = (i as f64 + 0.5, j as f64 + 0.5); !lot.occ.contains(&(i, j)) && lot.road(a, b) > 0.35 && !in_keep(a, b, 1.6) && self.great(a, b) > 1.5 && { let g = self.base(a, b); g.water < -1.1 && g.mount < 0.18 && g.h < 1.7 } };
            for q in 0..n { let a = (q as f64 + lot.r.range(0.1, 0.9)) / n as f64 * 6.28; let d = rad * 0.9 + lot.r.range(4.0, 10.0); let (cx, cy) = ((x + a.cos() * d).round() as i32, (y + a.sin() * d).round() as i32); let (mut u, bw, bh) = (-(lot.r.below(4) as i32) - 8, lot.r.below(4) as i32 + 8, lot.r.below(4) as i32 + 6); while u < bw { let w = 3 + lot.r.below(4) as i32; let mut v = -bh; while v < bh { let h = 3 + lot.r.below(5) as i32; let (x0, y0) = (cx + u, cy + v); let t: Vec<(i32, i32)> = (x0..x0 + w).flat_map(|i| (y0..y0 + h).map(move |j| (i, j))).collect(); v += h + 1; let ok = t.iter().filter(|(i, j)| good(&lot, *i, *j)).count(); if ok * 10 < t.len() * 8 { continue; } let sort = lot.r.next();
                let put = |lot: &mut Lot, s: u16, i: i32, j: i32, size: f64| { let seed = lot.r.next(); lot.occ.insert((i, j)); lot.things.push(Thing { s, x: i as f64 + 0.5, y: j as f64 + 0.5, z: 0.0, size, flip: seed > 0.5, seed, foot: (1, 1), dir: 0 }); };
                for (i, j) in t { if !good(&lot, i, j) { continue; } let s = if sort < 0.52 { crop } else if sort < 0.66 { if (i - x0) % 2 == 0 && (j - y0) % 2 == 0 { CHERRY } else { continue } } else if sort < 0.76 { if (i - x0) % 2 == 0 { FLOWERS } else { POPPIES } } else if sort < 0.84 { if lot.r.chance(0.16) { HAY } else { lot.occ.insert((i, j)); continue } } else { if lot.r.chance(0.10) { SHEEP } else if lot.r.chance(0.3) { GRASS } else { lot.occ.insert((i, j)); continue } }; let z = if s == CHERRY { 0.72 } else { 1.0 }; put(&mut lot, s, i, j, z); } if sort < 0.52 || (0.76..0.84).contains(&sort) { fields.push((x0 as f64, y0 as f64, (x0 + w) as f64, (y0 + h) as f64)); }
                for k in 0..w + 1 { let (i, j) = (x0 + k, y0 + h); if good(&lot, i, j) && lot.r.chance(0.8) { let t = lot.r.chance(0.13); put(&mut lot, if t { shade } else { HEDGE }, i, j, if t { 0.85 } else { 0.9 }); } } for k in 0..h { let (i, j) = (x0 + w, y0 + k); if good(&lot, i, j) && lot.r.chance(0.72) { let t = lot.r.chance(0.13); put(&mut lot, if t { shade } else { HEDGE }, i, j, if t { 0.85 } else { 0.9 }); } } } u += w + 1; }
                let e = lot.r.next(); lot.near(self, if e < 0.5 { BARN } else if e < 0.85 { WINDMILL } else { HAY }, cx as f64 + bw as f64 + 1.0, cy as f64 - bh as f64, if e < 0.85 { (2, 2) } else { (1, 1) }, 5.0, 18); }
            for _ in 0..n { let a = lot.r.range(0.0, 6.28); let q = rad + lot.r.range(0.0, 8.0); let (cx, cy) = (x + a.cos() * q, y + a.sin() * q); let sp = if lot.r.chance(0.5) { COW } else { SHEEP }; for _ in 0..4 { let (a, b) = (tile(cx + lot.r.range(-3.0, 3.0)) as f64 + 0.5, tile(cy + lot.r.range(-3.0, 3.0)) as f64 + 0.5); if lot.fits(self, a, b, (1, 1), 0.6) && self.great(a, b) > 1.2 { let d = lot.r.below(8) as u8; lot.put(sp, a, b, (1, 1), 1.0, false); lot.things.last_mut().unwrap().dir = d; } } }
        }
        let level = if story { 0.14 } else { clamp(g.h, 0.14, 1.6) }; let poles = if kind == Place::City { vec![] } else { let s = lot.roads.first().copied().unwrap_or(Seg::new(x, y, x, y, 0.0)); let along = s.a.1 == s.b.1; let mut v = vec![]; let mut d = 0.6; let o = s.w + 0.42; while d < s.len() { let spot = [0.0, 0.7, -0.7, 1.4, -1.4].into_iter().map(|m| { let (px, py) = s.at(clamp(d + m, 0.0, s.len())); if along { (px, py - o) } else { (px - o, py) } }).find(|&(a, b)| self.base(a, b).water < -0.5 && !in_keep(a, b, 0.0) && lot.road(a, b) > 0.12 && !lot.occ.contains(&(tile(a), tile(b)))); if let Some((a, b)) = spot { let seed = lot.r.next(); lot.things.push(Thing { s: POLE, x: a, y: b, z: 0.0, size: 1.0, flip: along, seed, foot: (1, 1), dir: 0 }); lot.occ.insert((tile(a), tile(b))); v.push((a, b)); } d += 5.6; } vec![v] };
        Settle { x, y, r: rad, kind, roads: lot.roads, things: lot.things, pads: vec![Pad { x, y, r: rad + 1.0, soft: 9.0, z: level, isle: false }], fields, plots: vec![], poles }
    }
    fn first_town(&self, mut r: Rng) -> Settle {
        let (d0, d1, up) = (r.range(-4.0, 1.0).round(), r.range(6.0, 11.0).round(), -r.range(15.0, 16.4).round()); let mut roads = vec![Seg::new(-28.0, 8.0, 27.0, 8.0, 0.56), Seg::new(-12.0, -21.0, -12.0, 23.0, 0.5), Seg::new(d0, 8.0, d0, 25.0, 0.46), Seg::new(-26.0, up, 13.0, up, 0.46), Seg::new(d1, 8.0, d1, 24.0, 0.46)]; if r.chance(0.7) { roads.push(Seg::new(-12.0, 20.0, d1, 20.0, 0.42)); }
        let mut lot = Lot { occ: HashSet::new(), things: vec![], roads, r }; for x in RAIL.0 as i32..RAIL.1 as i32 { lot.occ.insert((x, RAIL.2 as i32)); }
        let rt = (-24.0, -4.0); lot.occ.extend(cover(rt.0, rt.1, (10, 10))); lot.occ.extend(cover(-24.0, 1.5, (9, 6))); lot.near(self, STATION, -5.0, 12.0, (4, 2), 4.0, 30); lot.near(self, CHURCH, -17.0, 13.0, (3, 3), 5.0, 30); lot.near(self, CLOCK, -9.0, 10.5, (2, 2), 5.0, 30); lot.near(self, GATE_, -20.0, 5.0, (3, 2), 5.0, 30); lot.near(self, ARCADE, -19.0, -11.5, (6, 6), 6.0, 40); lot.near(self, FOUNTAIN, 4.0, 10.8, (2, 2), 6.0, 30); lot.near(self, WELL, -16.0, 4.0, (1, 1), 4.0, 20); lot.near(self, STATUE, -14.0, 2.0, (1, 1), 4.0, 20); for _ in 0..4 { lot.near(self, STALL, 1.0, 9.6, (1, 1), 8.0, 20); } lot.near(self, WINDMILL, 24.5, -4.0, (2, 2), 3.0, 30); lot.near(self, FACTORY, 16.0, 19.0, (3, 3), 5.0, 30);
        let g = self.base(0.0, 8.0); self.build(lot, 0.0, 8.0, 25.0, Place::Home, g)
    }
    fn east(&self, r: Rng) -> Settle {
        let roads = vec![Seg::new(38.0, -43.0, 66.0, -43.0, 0.6), Seg::new(56.0, -72.0, 56.0, -30.0, 0.6), Seg::new(56.0, -57.0, 72.0, -57.0, 0.6), Seg::new(63.0, -70.0, 63.0, -32.0, 0.5), Seg::new(46.0, -70.0, 46.0, -65.0, 0.5), Seg::new(40.0, -65.0, 72.0, -65.0, 0.5), Seg::new(56.0, -36.0, 72.0, -36.0, 0.5)];
        let mut lot = Lot { occ: HashSet::new(), things: vec![], roads, r }; lot.occ.extend(cover(52.0, -61.0, (4, 4))); lot.near(self, FOUNTAIN, 59.0, -52.0, (2, 2), 4.0, 20); lot.near(self, STATUE, 58.5, -46.0, (1, 1), 4.0, 20); let g = self.base(48.0, -48.0); self.build(lot, 54.0, -52.0, 20.0, Place::East, g)
    }
    fn west(&self, r: Rng) -> Settle {
        let roads = vec![Seg::new(-68.0, 42.0, -38.0, 42.0, 0.5), Seg::new(-55.0, 30.0, -55.0, 66.0, 0.5), Seg::new(-58.0, 57.0, -38.0, 57.0, 0.46)];
        let mut lot = Lot { occ: HashSet::new(), things: vec![], roads, r }; lot.occ.extend(cover(-64.0, 49.5, (9, 9))); lot.occ.extend(cover(-64.0, 59.0, (10, 13))); lot.near(self, WELL, -52.0, 39.0, (1, 1), 4.0, 20); for _ in 0..4 { lot.near(self, STALL, -47.0, 40.4, (1, 1), 6.0, 20); } let g = self.base(-48.0, 48.0); self.build(lot, -54.0, 48.0, 17.0, Place::West, g)
    }
    /// how far the nearest of the story's great roads is
    fn great(&self, x: f64, y: f64) -> f64 { self.fixed.roads.iter().map(|s| s.dist(x, y)).fold((y - RAIL.2 - 0.5).abs().max((RAIL.0 - x).max(x - RAIL.1).max(0.0)), f64::min) }

    // ---- roads between towns
    /// a right-angled way made into a country road: corners open into bends and straights drift, except where `hold` keeps it
    /// true and wherever it must meet a bridge square on
    fn wind(&self, pts: &[(f64, f64)], w: f64, reach: f64, hold: &dyn Fn(f64, f64) -> bool) -> Vec<Seg> {
        let mut p: Vec<(f64, f64)> = vec![pts[0]]; for q in pts.windows(2) { let l = (q[1].0 - q[0].0).hypot(q[1].1 - q[0].1); let n = l.round().max(1.0) as i32; if l < 0.5 { continue; } for i in 1..=n { let t = i as f64 / n as f64; p.push((lerp(q[0].0, q[1].0, t), lerp(q[0].1, q[1].1, t))); } }
        let n = p.len(); if n < 4 { return pts.windows(2).map(|q| Seg::new(q[0].0, q[0].1, q[1].0, q[1].1, w)).collect(); } let fixed: Vec<bool> = p.iter().enumerate().map(|(i, q)| i == 0 || i == n - 1 || hold(q.0, q.1) || self.base(q.0, q.1).water > -1.3).collect(); let mut m = vec![99.0f64; n]; let mut d = 0.0; for i in 0..n { d = if fixed[i] { 0.0 } else { d + 1.0 }; m[i] = d; } d = 0.0; for i in (0..n).rev() { d = if fixed[i] { 0.0 } else { d + 1.0 }; m[i] = m[i].min(d); }
        let m: Vec<f64> = m.iter().map(|d| smooth(2.5, 13.0, *d)).collect(); let nz = self.noise(19); let mut out = p.clone();
        for amp in [1.0, 0.6, 0.25, 0.0] {
            for i in 0..n { let r = (m[i] * 9.0) as usize; let (a, b) = (i.saturating_sub(r), (i + r).min(n - 1)); let r = (i - a).min(b - i); let (a, b) = (i - r, i + r); let (mut x, mut y, mut k) = (0.0, 0.0, 0.0); for (j, q) in p.iter().enumerate().take(b + 1).skip(a) { let e = 1.0 - (j as f64 - i as f64).abs() / (r as f64 + 1.0); x += q.0 * e; y += q.1 * e; k += e; } let (x, y) = (x / k, y / k); let e = m[i] * amp * reach; out[i] = (x + (nz.at(x / 23.0, y / 23.0) * 1.1 + nz.at(x / 9.0, y / 9.0) * 0.28) * e, y + (nz.at(x / 23.0 + 70.0, y / 23.0) * 1.1 + nz.at(x / 9.0 + 70.0, y / 9.0) * 0.28) * e); }
            if amp == 0.0 || (0..n).all(|i| m[i] == 0.0 || self.base(out[i].0, out[i].1).water < -0.75) { break; }
        }
        let mut v = vec![]; let mut i = 0; while i < n - 1 { let j = (i + 2).min(n - 1); let straight = |a: usize, b: usize| (a..=b).all(|k| m[k] == 0.0) && (out[a].0 == out[b].0 || out[a].1 == out[b].1); let mut j = j; if straight(i, j) { while j + 1 < n && straight(i, j + 1) { j += 1; } } else if m[i] == 0.0 || m[j] == 0.0 { j = i + 1; } v.push(Seg::new(out[i].0, out[i].1, out[j].0, out[j].1, w)); i = j; } v
    }
    fn link(&mut self, i: i32, j: i32, right: bool) -> Option<Rc<Link>> { if let Some(l) = self.links.get(&(i, j, right)) { return l.clone(); } let l = self.route(i, j, right).map(Rc::new); self.links.insert((i, j, right), l.clone()); l }
    fn route(&mut self, i: i32, j: i32, right: bool) -> Option<Link> {
        let a = self.town(i, j)?; let b = if right { self.town(i + 1, j) } else { self.town(i, j + 1) }?; if (a.r > 24.0 || b.r > 24.0) && a.kind != Place::Home && b.kind != Place::Home { return None; } let mut r = Rng::new(cell(self.seed.1 ^ 0x77, i * 2 + right as i32, j)); let mut best: Option<(f64, Vec<Seg>)> = None;
        for k in 0..6 { let f = if k == 0 { 0.5 } else { r.range(0.2, 0.8) }; let s = if right { let m = lerp(a.x, b.x, f).round(); vec![Seg::new(a.x, a.y, m, a.y, 0.36), Seg::new(m, a.y, m, b.y, 0.36), Seg::new(m, b.y, b.x, b.y, 0.36)] } else { let m = lerp(a.y, b.y, f).round(); vec![Seg::new(a.x, a.y, a.x, m, 0.36), Seg::new(a.x, m, b.x, m, 0.36), Seg::new(b.x, m, b.x, b.y, 0.36)] }; let mut cost = 0.0; let mut run = 0.0; for q in &s { let mut d = 0.0; while d < q.len() { let (x, y) = q.at(d); let g = self.base(x, y); if g.water > -0.4 { run += 2.0; cost += 4.0; if run > 13.0 { cost += 1e6; } } else { run = 0.0; } cost += g.h * 0.6 + g.mount * 2.0 + if in_keep(x, y, 1.0) { 1e6 } else { 0.0 }; d += 2.0; } if run > 0.0 { cost += 1e6; } run = 0.0; } if best.as_ref().is_none_or(|b| cost < b.0) { best = Some((cost, s)); } }
        let (cost, roads) = best?; if cost > 1e5 { return None; } let mut l = Link::default(); for s in &roads { self.bridges(s, &mut l); } let mut pts = vec![roads[0].a]; pts.extend(roads.iter().map(|s| s.b)); let (ca, cb) = ((a.x, a.y, a.r), (b.x, b.y, b.r)); l.roads = self.wind(&pts, 0.36, 9.0, &|x, y| (x - ca.0).abs().max((y - ca.1).abs()) < ca.2 + 1.5 || (x - cb.0).abs().max((y - cb.1).abs()) < cb.2 + 1.5 || focus(x, y) < 50.0); let mut d = 9.0; let s = roads[0]; while d < s.len() { let (x, y) = s.at(d); if self.base(x, y).water < -1.0 && d < a.r + 3.0 && r.chance(0.6) { let o = s.w + 0.45; let along = s.a.1 == s.b.1; let (x, y) = if along { (x, y + o) } else { (x + o, y) }; l.things.push(Thing { s: SIGN, x, y, z: 0.0, size: 1.0, flip: !along, seed: r.next(), foot: (1, 1), dir: 0 }); } d += 17.0; } Some(l)
    }
    /// stone bridges wherever a road meets a river
    fn bridges(&self, s: &Seg, l: &mut Link) {
        let along = s.a.1 == s.b.1; let mut d = 0.0; let mut from: Option<f64> = None; let len = s.len();
        while d <= len { let (x, y) = s.at(d); let wet = self.base(x, y).water > -0.35; if wet && from.is_none() { from = Some(d); } if let (false, Some(f)) = (wet, from) { let (mid, span) = ((f + d) / 2.0, d - f + 1.6); let n = (span / 4.8).ceil().max(1.0); for k in 0..n as i32 { let (x, y) = s.at(mid + (k as f64 - (n - 1.0) / 2.0) * 4.8); l.things.push(Thing { s: BRIDGE, x, y, z: -0.02, size: 1.0, flip: !along, seed: 0.5, foot: if along { (5, 1) } else { (1, 5) }, dir: 0 }); } let e = n * 2.4; let (p, q) = (s.at(mid - e), s.at(mid + e)); l.decks.push((p.0, p.1, q.0, q.1, 0.97)); for (x, y) in [s.at(mid - e - 1.2), s.at(mid + e + 1.2)] { l.pads.push(Pad { x, y, r: 1.5, soft: 4.0, z: 0.93, isle: false }); } from = None; } d += 0.5; }
    }
    fn great_roads(&self) -> Link {
        let mut l = Link::default(); for w in WAYS { self.bridges(&Seg::new(w.0, w.1, w.2, w.3, 0.5), &mut l); } let hold = |x: f64, y: f64| (x.abs() < 29.0 && y.abs() < 24.0) || (x > 36.0 && y < -27.0) || (x < -36.0 && y > 27.0) || (y - GATE.2).abs() < 3.0 && x > 50.0 || (y - 8.0).abs() < 1.0 && x > 0.0 && x < 34.0; for (path, reach) in [(&[(-12.0, 8.0), (66.0, 8.0), (66.0, -43.0), (40.0, -43.0)][..], 3.2), (&[(-12.0, 8.0), (-12.0, -18.0), (-66.0, -18.0), (-66.0, 42.0), (-40.0, 42.0)][..], 3.6), (&[(26.0, 8.0), (26.0, -14.0)][..], 0.0), (&[(58.0, -14.0), (66.0, -14.0)][..], 0.0)] { l.roads.extend(self.wind(path, 0.5, reach, &hold)); } l.decks.push((RAIL.0, RAIL.2 + 0.5, RAIL.1, RAIL.2 + 0.5, 0.17)); for i in 0..((RAIL.1 - RAIL.0) / 3.0) as i32 { l.pads.push(Pad { x: RAIL.0 + i as f64 * 3.0, y: RAIL.2 + 0.5, r: 2.4, soft: 5.0, z: 0.14, isle: false }); }
        let (x0, x1, y) = GATE; let th = |s, x: f64, y: f64, foot| Thing { s, x, y, z: 0.0, size: 1.0, flip: false, seed: 0.3, foot, dir: 0 }; let mut x = x0 + 1.5; while x < x1 - 1.0 { l.things.push(th(GG_DECK, x, y, (1, 1))); x += 1.0; } for t in [0.24, 0.76] { l.things.push(th(GG_TOWER, lerp(x0, x1, t).round(), y, (1, 2))); } l.roads.push(Seg::new(x0, y, x1, y, 0.5)); l.decks.push((x0 + 1.0, y, x1 - 1.0, y, 1.03)); for x in [x0 - 0.6, x1 + 0.6] { l.pads.push(Pad { x, y, r: 1.7, soft: 6.0, z: 1.0, isle: false }); }
        for x in [RAIL.0 + 1.0, RAIL.1 - 1.0] { l.things.push(Thing { s: STATION, x, y: RAIL.2 - 1.0, z: 0.0, size: 1.0, flip: false, seed: 0.4, foot: (4, 2), dir: 0 }); l.pads.push(Pad { x, y: RAIL.2, r: 3.6, soft: 7.0, z: 0.14, isle: false }); } for x in RAIL.0 as i32..RAIL.1 as i32 { l.things.push(th(TRACK, x as f64 + 0.5, RAIL.2 + 0.5, (1, 1))); } l
    }

    // ---- real places
    /// the grounds a monument stands in: pools, lawns, paving and planted rows, laid out from its front door
    fn grounds(&self, w: &mut Wonder, flip: bool) {
        let (x, y, s) = (w.x, w.y, w.s); let f = w.things[0].foot; let front = if flip { f.0 } else { f.1 } as f64 / 2.0; let wide = if flip { f.1 } else { f.0 } as f64 / 2.0; let dry = |a: f64, b: f64| { let g = self.base(a, b); g.water < -0.9 }; // across: to the side, out: away from the door
        let at = |across: f64, out: f64| if flip { (x + out, y + across) } else { (x + across, y + out) }; let plot = |a0: f64, a1: f64, o0: f64, o1: f64, lay| { let (p, q) = (at(a0, o0), at(a1, o1)); Plot { x0: p.0.min(q.0), y0: p.1.min(q.1), x1: p.0.max(q.0), y1: p.1.max(q.1), lay } }; let mut plots = vec![]; let mut trees: Vec<(u16, f64, f64, f64)> = vec![]; let mut deep = 0.0;
        match s {
            TAJ => { deep = 11.0; plots.extend([plot(-4.6, 4.6, front, front + deep, Lay::Lawn), plot(-1.5, 1.5, front, front + deep, Lay::Pave), plot(-4.6, 4.6, front + 4.9, front + 6.1, Lay::Pave), plot(-0.62, 0.62, front + 0.9, front + deep - 0.7, Lay::Pool)]); for i in 0..10 { let o = front + 0.8 + i as f64 * 1.08; for a in [-1.95, 1.95] { trees.push((CYPRESS, a, o, 0.55)); } if i % 3 == 1 { for a in [-3.6, 3.6] { trees.push((OAK2, a, o, 0.7)); } } } }
            EIFFEL => { deep = 10.0; plots.extend([plot(-wide - 0.4, wide + 0.4, -front - 0.4, front + 0.4, Lay::Pave), plot(-3.4, 3.4, front, front + deep, Lay::Pave), plot(-1.7, 1.7, front + 0.9, front + deep, Lay::Lawn)]); for i in 0..6 { for a in [-2.6, 2.6, -3.7, 3.7] { trees.push((OAK2, a, front + 1.3 + i as f64 * 1.55, 0.62)); } } }
            ROTUNDA => { deep = 4.6; plots.extend([plot(-4.0, 4.0, front - 0.3, front + deep, Lay::Lawn), plot(-3.3, 3.3, front + 0.5, front + 3.7, Lay::Pool)]); for a in [-3.8, 3.8] { trees.extend([(WILLOW, a, front + 0.5, 0.8), (CYPRESS, a, front + 2.6, 0.8), (BUSH, a, front + 3.8, 1.0)]); } }
            COLOSSEUM | GATEWAY_INDIA | BIGBEN => { plots.push(plot(-wide - 1.6, wide + 1.6, -front - 1.4, front + 2.2, Lay::Pave)); for a in [-wide - 1.2, wide + 1.2] { for o in [-front - 0.6, 0.3, front + 1.6] { trees.push((if s == GATEWAY_INDIA { PALM } else { CYPRESS }, a, o, 0.8)); } } }
            ARC => { deep = 9.0; plots.extend([plot(-4.6, 4.6, -4.2, 4.2, Lay::Pave), plot(-1.4, 1.4, 4.0, 4.0 + deep, Lay::Pave)]); for i in 0..6 { for a in [-1.9, 1.9] { trees.push((OAK2, a, 4.8 + i as f64 * 1.45, 0.7)); } } }
            PISA | PARTHENON => { plots.extend([plot(-4.2, 4.2, -3.6, 5.2, Lay::Lawn), plot(-0.7, 0.7, front - 0.2, 5.6, Lay::Pave), plot(-wide - 0.5, wide + 0.5, -front - 0.5, front + 0.5, Lay::Pave)]); for a in [-3.8, 3.8] { for o in [-2.8, -0.4, 2.0, 4.4] { trees.push((CYPRESS, a, o, 0.85)); } } }
            PAGODA => { plots.extend([plot(-4.0, 4.0, -3.4, 6.2, Lay::Lawn), plot(-0.55, 0.55, front - 0.2, 6.6, Lay::Pave), plot(1.4, 3.6, front + 0.9, front + 3.4, Lay::Pool)]); for (a, o) in [(-3.4, -2.6), (-3.3, 0.6), (3.4, -2.4), (-2.4, 3.4), (-3.2, 5.4), (3.6, 5.6)] { trees.push((CHERRY, a, o, 0.95)); } trees.push((BAMBOO, 3.3, 0.6, 0.9)); }
            OPERA => plots.push(plot(-wide - 1.0, wide + 1.0, -front - 1.0, front + 1.8, Lay::Pave)), PYRAMID => { for (a, o) in [(-wide - 0.6, front + 0.8), (-wide + 0.6, front + 1.4), (wide + 0.4, front + 0.6)] { trees.push((PALM, a, o, 0.9)); } } _ => {}
        }
        if plots.iter().any(|p| !dry(p.x0, p.y0) || !dry(p.x1, p.y1) || !dry(p.x0, p.y1) || !dry(p.x1, p.y0)) { return; } let taken: HashSet<(i32, i32)> = w.things.iter().flat_map(|t| cover(t.x, t.y, (t.foot.0 as i32, t.foot.1 as i32))).collect(); let z = w.pads.first().map_or(0.14, |p| p.z);
        if deep > 0.0 { let c = at(0.0, front + deep / 2.0); w.pads.push(Pad { x: c.0, y: c.1, r: deep * 0.62 + 1.0, soft: 4.0, z, isle: false }); } for (i, (s, a, o, size)) in trees.into_iter().enumerate() { let (a, b) = at(a, o); if taken.contains(&(tile(a), tile(b))) { continue; } w.things.push(Thing { s, x: a, y: b, z: 0.0, size, flip: i % 2 == 0, seed: cell01(77, i as i32, s as i32), foot: (1, 1), dir: 0 }); } w.plots = plots;
    }
    fn near_wonders(&self) -> Vec<Rc<Wonder>> {
        let one = |s, x: f64, y: f64, foot: (u8, u8), flip, isle, z| { let f = if flip { (foot.1, foot.0) } else { foot }; let mut w = Wonder { s, x, y, things: vec![Thing { s, x, y, z: 0.0, size: 1.0, flip, seed: 0.4, foot: f, dir: 0 }], pads: vec![Pad { x, y, r: foot.0.max(foot.1) as f64 * 0.72, soft: if isle { 1.8 } else { 4.0 }, z, isle }], plots: vec![] }; if !isle { self.grounds(&mut w, flip); } Rc::new(w) };
        vec![one(ROTUNDA, -24.0, -4.0, (6, 6), false, false, 0.14), one(LIBERTY, 17.0, -39.0, (3, 3), false, true, 0.2), one(EIFFEL, 52.0, -61.0, (4, 4), false, false, 0.14), one(TAJ, -64.0, 49.5, (7, 7), false, false, 0.14), one(GATEWAY_INDIA, -37.5, 37.5, (5, 3), true, false, 0.16), one(LIGHTHOUSE, 27.0, -22.0, (2, 2), false, true, 0.3)]
    }
    fn wonder(&mut self, i: i32, j: i32) -> Option<Rc<Wonder>> { if let Some(t) = self.wonders.get(&(i, j)) { return t.clone(); } let t = self.marvel(i, j).map(Rc::new); self.wonders.insert((i, j), t.clone()); t }
    fn marvel(&mut self, i: i32, j: i32) -> Option<Wonder> {
        const POOL: [(u16, i32, i32); 12] = [(COLOSSEUM, 8, 7), (BIGBEN, 5, 2), (PISA, 3, 3), (PYRAMID, 8, 8), (PARTHENON, 5, 4), (STONEHENGE, 4, 4), (PAGODA, 3, 3), (ARC, 4, 3), (OPERA, 6, 5), (MOAI, 3, 1), (WALL_TOWER, 2, 2), (TORII, 3, 1)]; let mut r = Rng::new(cell(self.seed.0 ^ 0xa11, i, j)); let first = (i * 5 + j * 7).rem_euclid(12) as usize + self.seed.0 as usize % 12;
        for t in 0..16 {
            let (s, w, h) = POOL[(first + t / 3) % 12]; let (x, y) = (((i as f64 + r.range(0.12, 0.88)) * MARK).round(), ((j as f64 + r.range(0.12, 0.88)) * MARK).round()); let g = self.base(x, y); let size = w.max(h) as f64; if focus(x, y) < 48.0 { continue; }
            let ok = match s { PYRAMID => g.warm > 0.12 && g.wet < 0.1 && g.water < -7.0 && g.mount < 0.3, OPERA | MOAI => g.sea > -9.0 && g.water < -size * 0.6 && g.mount < 0.3, TORII => g.water > 0.5 && g.water < 2.6, WALL_TOWER => g.mount > 0.45 && g.water < -8.0, PAGODA => g.water < -5.0 && g.wet > -0.1, STONEHENGE | PARTHENON => g.water < -6.0 && g.mount < 0.5 && g.h > 0.3, _ => g.water < -size && g.mount < 0.3 }; if !ok { continue; }
            if self.towns_near(x, y).iter().any(|t| (t.x - x).hypot(t.y - y) < t.r + size + 5.0) || self.links_near(x, y).iter().any(|l| l.roads.iter().any(|q| q.dist(x, y) < size * 0.75 + 4.5)) { continue; }
            let flip = r.chance(0.5) && !matches!(s, PISA | BIGBEN); let foot = if flip { (h as u8, w as u8) } else { (w as u8, h as u8) }; let z = if s == TORII { 0.0 } else { clamp(g.h, 0.16, 6.0) }; let mut things = vec![Thing { s, x, y, z: 0.0, size: 1.0, flip, seed: 0.4, foot, dir: 0 }]; let mut pads = if s == TORII { vec![] } else { vec![Pad { x, y, r: size * 0.7, soft: 5.0, z, isle: false }] };
            if s == WALL_TOWER { // the wall climbs along the ridge from tower to tower
                let (mut a, mut b) = (x, y); let mut ax = r.chance(0.5); for leg in 0..7 { let n = 2 + r.below(4); let sg = if leg % 2 == 0 { 1.0 } else { -1.0 } * if r.chance(0.8) { 1.0 } else { -1.0 }; let (dx, dy) = if ax { (1.0, 0.0) } else { (0.0, sg) }; for k in 0..n { let d = 1.55 + k as f64 * 2.0; let (p, q) = (a + dx * d, b + dy * d); if self.base(p, q).water > -2.0 { break; } things.push(Thing { s: WALL, x: p, y: q, z: 0.0, size: 1.0, flip: !ax, seed: 0.5, foot: if ax { (2, 1) } else { (1, 2) }, dir: 0 }); pads.push(Pad { x: p, y: q, r: 1.0, soft: 2.0, z: clamp(self.base(p, q).h, 0.2, 9.0), isle: false }); } let d = 1.1 + n as f64 * 2.0; a += dx * d; b += dy * d; let g = self.base(a, b); if g.water > -2.0 { break; } things.push(Thing { s: WALL_TOWER, x: a, y: b, z: 0.0, size: 1.0, flip: false, seed: 0.5, foot: (2, 2), dir: 0 }); pads.push(Pad { x: a, y: b, r: 1.3, soft: 2.5, z: clamp(g.h, 0.2, 9.0), isle: false }); ax = !ax; }
            }
            let mut w = Wonder { s, x, y, things, pads, plots: vec![] }; self.grounds(&mut w, flip); return Some(w);
        }
        None
    }
    pub fn wonders_near(&mut self, x: f64, y: f64) -> Vec<Rc<Wonder>> { let k = ((x / MARK).floor() as i32, (y / MARK).floor() as i32); let mut v: Vec<_> = self.marks.iter().filter(|m| (m.x - x).hypot(m.y - y) < 60.0).cloned().collect(); for i in -1..=1 { for j in -1..=1 { if let Some(w) = self.wonder(k.0 + i, k.1 + j) { v.push(w); } } } v }

    // ---- a chunk of finished land
    pub fn chunk(&mut self, cx: i32, cy: i32) -> Rc<Chunk> { if let Some(c) = self.chunks.get(&(cx, cy)) { return c.clone(); } let c = Rc::new(self.make(cx, cy)); self.chunks.insert((cx, cy), c.clone()); c }
    fn make(&mut self, cx: i32, cy: i32) -> Chunk {
        let (x0, y0, side) = ((cx * CH) as f64, (cy * CH) as f64, CH as f64); let mid = (x0 + side / 2.0, y0 + side / 2.0); let (ts, ls, ws) = (self.towns_near(mid.0, mid.1), self.links_near(mid.0, mid.1), self.wonders_near(mid.0, mid.1));
        let close = |x: f64, y: f64, r: f64| x + r > x0 && x - r < x0 + side && y + r > y0 && y - r < y0 + side; let roads: Vec<Seg> = ts.iter().flat_map(|t| &t.roads).chain(ls.iter().flat_map(|l| &l.roads)).filter(|s| s.a.0.min(s.b.0) < x0 + side + 3.0 && s.a.0.max(s.b.0) > x0 - 3.0 && s.a.1.min(s.b.1) < y0 + side + 3.0 && s.a.1.max(s.b.1) > y0 - 3.0).copied().collect();
        let pads: Vec<Pad> = ts.iter().flat_map(|t| &t.pads).chain(ls.iter().flat_map(|l| &l.pads)).chain(ws.iter().flat_map(|w| &w.pads)).filter(|p| close(p.x, p.y, p.r + p.soft + 1.0)).copied().collect(); let fields: Vec<_> = ts.iter().flat_map(|t| &t.fields).filter(|f| f.0 < x0 + side && f.2 > x0 && f.1 < y0 + side && f.3 > y0).copied().collect(); let plots: Vec<Plot> = ws.iter().flat_map(|w| &w.plots).chain(ts.iter().flat_map(|t| &t.plots)).filter(|p| p.x0 < x0 + side + 1.0 && p.x1 > x0 - 1.0 && p.y0 < y0 + side + 1.0 && p.y1 > y0 - 1.0).copied().collect(); let paved: Vec<(f64, f64, f64)> = ts.iter().filter(|t| t.kind != Place::Hamlet && t.kind != Place::Home).map(|t| (t.x, t.y, t.r * if matches!(t.kind, Place::City | Place::East) { 0.95 } else { 0.35 })).collect();
        // the slow, wide shapes are worked out on a coarse grid; coasts and rivers at every point
        let (n1, mut a, mut b, mut hh, mut ww, mut rr) = (N, vec![0u8; N * N * 4], vec![0u8; N * N * 4], vec![0f32; N * N], vec![0f32; N * N], vec![0f32; N * N]); let dry = self.noise(20); let step = 1.0 / RES as f64; const Q: usize = 2; let m = n1 / Q + 1; let mut coarse = Vec::with_capacity(m * m); for j in 0..m { for i in 0..m { coarse.push(self.base(x0 + (i * Q) as f64 * step, y0 + (j * Q) as f64 * step)); } }
        for j in 0..n1 { for i in 0..n1 {
            let (x, y) = (x0 + (i as f64 + 0.5) * step, y0 + (j as f64 + 0.5) * step); let (fx, fy) = ((i as f64 + 0.5) / Q as f64, (j as f64 + 0.5) / Q as f64); let (ix, iy) = (fx as usize, fy as usize); let (fx, fy) = (fx - ix as f64, fy - iy as f64); let c = [&coarse[iy * m + ix], &coarse[iy * m + ix + 1], &coarse[(iy + 1) * m + ix], &coarse[(iy + 1) * m + ix + 1]]; let mix = |f: &dyn Fn(&Ground) -> f64| lerp(lerp(f(c[0]), f(c[1]), fx), lerp(f(c[2]), f(c[3]), fx), fy);
            let mut g = Ground { water: mix(&|g| g.water), sea: mix(&|g| g.sea), h: mix(&|g| g.h), warm: mix(&|g| g.warm), wet: mix(&|g| g.wet), mount: mix(&|g| g.mount) }; let mut road = 9.0f64; let mut wide = 0.5; for s in &roads { let d = s.dist(x, y) - s.w; if d < road { road = d; wide = s.w; } } self.level(&pads, x, y, &mut g);
            let keep = KEEP.iter().map(|q| (x - q.0).min(q.2 - x).min(y - q.1).min(q.3 - y)).fold(-9.0, f64::max); if keep > -2.0 && g.water < 0.0 { g.h = lerp(g.h, 0.14, smooth(-2.0, -0.4, keep)); }
            let k = j * n1 + i; let field = fields.iter().map(|f| (x - f.0).min(f.2 - x).min(y - f.1).min(f.3 - y)).fold(-9.0, f64::max); let town = paved.iter().map(|p| smooth(p.2 + 1.5, p.2 - 1.5, (x - p.0).hypot(y - p.1) + dry.at(x * 0.5, y * 0.5) * 1.6)).fold(0.0, f64::max); let pave = town.max(smooth(0.5, 0.6, wide) * smooth(0.6, 0.1, road)).max(smooth(-0.3, 0.3, keep) * 0.85);
            let mut pave = pave; let mut lawn = 0.0f64; if keep > 0.0 { if let Some(q) = garden(x, y) { let e = smooth(-0.13, 0.13, q.0); lawn = e; pave = lerp(pave, 0.0, e); } } for q in &plots { let d = q.inside(x, y); match q.lay { Lay::Pave => pave = pave.max(smooth(-0.12, 0.12, d)), Lay::Lawn => { let e = smooth(-0.12, 0.12, d); lawn = lerp(lawn, 1.0, e); pave = lerp(pave, 0.0, e); } Lay::Pool => { if d > -0.3 { pave = pave.max(smooth(-0.3, -0.18, d)); lawn *= 1.0 - smooth(-0.3, -0.18, d); g.water = (d * 3.0).clamp(-0.9, 1.4); g.h = if d > 0.0 { -0.1 } else { g.h.max(0.14) }; } } } }
            hh[k] = g.h as f32; ww[k] = g.water as f32; rr[k] = road as f32; let u = |v: f64| (sat(v) * 255.0 + 0.5) as u8;
            if g.water > 2.5 { a[k * 4] = u(0.5 + g.water / 6.0); a[k * 4 + 1] = u(0.5 - road / 4.0); continue; }
            let snow = smooth(0.3, 0.52, -g.warm + (g.h - 3.4) * 0.3); let beach = smooth(2.4, 0.6, -g.sea + dry.at(x * 0.7, y * 0.7) * 0.8) * (1.0 - g.mount) * (1.0 - smooth(0.6, 1.2, g.h)); let sand = (smooth(0.2, 0.38, g.warm) * smooth(0.05, -0.15, g.wet)).max(beach); let green = smooth(-0.15, 0.4, g.wet + dry.fbm(x / 9.0, y / 9.0, 2) * 0.45) * (1.0 - sand); let rock = smooth(1.6, 4.2, g.h + dry.at(x * 0.4, y * 0.4) * 0.8) * smooth(0.1, 0.4, g.mount); let (green, sand) = (lerp(green, 0.62, lawn), sand * (1.0 - lawn));
            a[k * 4] = u(0.5 + g.water / 6.0); a[k * 4 + 1] = u(0.5 - road / 4.0); a[k * 4 + 2] = u(pave); a[k * 4 + 3] = u(0.5 + field); b[k * 4] = u(green * (1.0 - rock) * 0.72); b[k * 4 + 1] = u(sand * (1.0 - snow)); b[k * 4 + 2] = u(rock); b[k * 4 + 3] = u(snow);
        } }
        let mut c = Chunk { cx, cy, a, b, h: hh, things: vec![], roads, water: ww, road: rr, lights: vec![] }; let mut occ: HashSet<(i32, i32)> = HashSet::new(); let mut v: Vec<Thing> = vec![]; let here = |t: &Thing| (t.x, t.y) >= (x0, f64::MIN) && t.x < x0 + side && t.y >= y0 && t.y < y0 + side;
        for t in ls.iter().flat_map(|l| &l.things).chain(ws.iter().flat_map(|w| &w.things)).chain(std::iter::once(&EDGE)).chain(ts.iter().flat_map(|t| &t.things)) { if t.foot.0 == 0 { for q in ws.iter().flat_map(|w| &w.plots) { for i in tile(q.x0)..=tile(q.x1 - 0.01) { for j in tile(q.y0)..=tile(q.y1 - 0.01) { occ.insert((i, j)); } } } continue; } let f = (t.foot.0 as i32, t.foot.1 as i32); if !close(t.x, t.y, f.0.max(f.1) as f64) { continue; } let on = |o: &HashSet<(i32, i32)>| cover(t.x, t.y, f).any(|k| o.contains(&k)); let fixed = matches!(t.s, BRIDGE | GG_DECK | GG_TOWER | TRACK); if !fixed && ws.iter().any(|w| w.things.iter().any(|q| std::ptr::eq(q, t))) && t.size < 1.0 { occ.extend(cover(t.x, t.y, f)); if here(t) { v.push(*t); } continue; } if !fixed && (on(&occ) || on(&self.taken)) { continue; } if matches!(t.s, LAMP | BENCH | SIGN) && c.roads.iter().any(|s| s.dist(t.x, t.y) < s.w) { continue; } if !fixed && !matches!(t.s, LAMP | POLE | BENCH | SIGN) && c.roads.iter().any(|s| cover(t.x, t.y, f).any(|(i, j)| s.dist(i as f64 + 0.5, j as f64 + 0.5) < s.w - 0.1)) { continue; } occ.extend(cover(t.x, t.y, f)); if here(t) { v.push(*t); } }
        self.grow(&c, &occ, &mut v); for j in 0..n1 { for i in 0..n1 { let k = j * n1 + i; if c.b[k * 4] == 0 || c.b[k * 4 + 1] > 120 || c.a[k * 4 + 2] > 90 || c.a[k * 4 + 3] > 128 { continue; } let (x, y) = (x0 + (i as f64 + 0.5) * step, y0 + (j as f64 + 0.5) * step); let g = c.b[k * 4] as f64 / 255.0; let d = self.wood(x, y, g / 0.72, c.h[k] as f64, focus(x, y) < 27.0).1 * smooth(0.0, 1.2, c.road[k] as f64); c.b[k * 4] = (lerp(g, 1.0, d) * 255.0) as u8; } } for t in &mut v { t.z = if matches!(t.s, BRIDGE | GG_DECK | GG_TOWER | TORII | LILY) { t.z } else if t.s == TRACK { (-2..=2).map(|i| c.height(t.x + i as f64 * 0.25, t.y)).fold(0.15, f64::max) + 0.02 } else { c.height(t.x, t.y) }; } v.sort_by(|a, b| (a.x + a.y).total_cmp(&(b.x + b.y))); c.lights = v.iter().filter_map(|t| { let f = t.foot.0.max(t.foot.1) as f64; match t.s { LAMP => Some([t.x, t.y, t.z, 1.75]), HOME | HOME2 | HOME3 | HOME4 | HOME5 | SHOP | STALL | CHURCH | OFFICE | DECO | GLASS | FLATS | FACTORY | STATION | LIGHTHOUSE | ARCADE => Some([t.x + f * 0.28, t.y + f * 0.28, t.z, 0.8 + f * 0.62]), _ => None } }).collect(); c.things = v; c
    }
    fn level(&self, pads: &[Pad], x: f64, y: f64, g: &mut Ground) { for p in pads { let d = (x - p.x).hypot(y - p.y); let k = smooth(p.r + p.soft, p.r, d); if k <= 0.0 { continue; } if p.isle { g.water = g.water.min(d - p.r - p.soft * 0.6); g.sea = g.sea.min(g.water); if g.water < 0.0 { g.h = p.z * smooth(0.0, 0.7, -g.water); } } else if g.water < 0.0 { g.h = lerp(g.h, p.z, k * smooth(0.0, 0.5, -g.water)); } } }
    /// how much of a wood stands here, and how deep inside it this is
    fn wood(&self, x: f64, y: f64, green: f64, h: f64, town: bool) -> (f64, f64) { let grove = Noise(self.seed.2 ^ 0x3c1); let wood = grove.fbm(x / 27.0, y / 27.0 + 40.0, 3) + (green - 0.45) * 0.34 + smooth(0.5, 2.0, h) * 0.10 - if town { 0.22 } else { 0.0 }; let glade = smooth(0.34, 0.46, grove.at(x / 8.5 + 90.0, y / 8.5)); (wood, smooth(0.09, 0.19, wood) * (1.0 - glade)) }
    /// whatever grows by itself
    fn grow(&self, c: &Chunk, occ: &HashSet<(i32, i32)>, out: &mut Vec<Thing>) {
        let sd = self.seed.2; let (grove, bloom) = (Noise(sd ^ 0x3c1), Noise(sd ^ 0x9d5));
        for j in 0..CH { for i in 0..CH {
            let (tx, ty) = (c.cx * CH + i, c.cy * CH + j); if occ.contains(&(tx, ty)) || self.taken.contains(&(tx, ty)) { continue; } let r = |k: u32| cell01(sd.wrapping_add(k * 7717), tx, ty); let (x, y) = (tx as f64 + 0.5 + (r(1) - 0.5) * 0.7, ty as f64 + 0.5 + (r(2) - 0.5) * 0.7); let (w, road, h) = (c.sample(&c.water, x, y), c.sample(&c.road, x, y), c.height(x, y)); if in_keep(x, y, 0.25) {
                // small formal gardens with walks between them; neighbours are never the same. Tall things stand at the back
                let (gx, gy) = (tx as f64 + 0.5, ty as f64 + 0.5); let Some((_, dx, dy, gi, gj)) = garden(gx, gy) else { if r(3) < 0.08 { push(out, GRASS2, x, y, 0.7, r(5)); } continue; };
                if [(1, 0), (0, 1), (1, 1)].iter().any(|q| self.taken.contains(&(tx - q.0, ty - q.1))) { continue; } let t = |k: u32| cell01(sd.wrapping_add(9001 + k * 131), gi, gj); let (mid, corner, back) = (dx.abs() < 1.0 && dy.abs() < 1.0, dx.abs() > 1.0 && dy.abs() > 1.0, dx + dy < 0.5); let heart = mid && dx < 0.0 && dy < 0.0; let tree = [CHERRY, OAK2, BIRCH, OAK][(t(2) * 4.0) as usize]; let bed = if t(3) < 0.5 { FLOWERS } else { POPPIES };
                let pick = match (gi * 3 + gj * 2 + (sd % 97) as i32).rem_euclid(8) { 0 => if heart { Some((CHERRY, 0.95)) } else if corner { Some((BUSH, 0.5)) } else if !mid { Some((bed, 0.85)) } else { None }, 1 => if heart { Some((STATUE, 0.95)) } else if corner { Some(if back { (CYPRESS, 0.6) } else { (BUSH, 0.5) }) } else if !mid { Some((bed, 0.8)) } else { None },
                    2 => if heart { Some((FOUNTAIN, 0.62)) } else if !mid { Some(if corner { (BUSH, 0.55) } else { (HEDGE, 0.55) }) } else { None }, 3 => if corner { Some((tree, if back { 0.66 } else { 0.54 })) } else if !mid && dx.abs() < 1.0 { Some((BENCH, 0.85)) } else { Some((GRASS, 0.6)) }, 4 => if r(3) < 0.75 { Some((if r(4) < 0.6 { bed } else { GRASS2 }, 0.6 + r(6) * 0.4)) } else { None },
                    5 => if heart { Some((OAK, 1.02)) } else if !mid && !corner && !back { Some((BENCH, 0.9)) } else if !mid { Some((GRASS, 0.7)) } else { None }, 6 => if heart { Some((CYPRESS, 0.8)) } else if corner { Some((BUSH, 0.58)) } else if !mid && r(3) < 0.5 { Some((BENCH, 0.85)) } else if !mid { Some((bed, 0.8)) } else { None }, _ => if heart { Some((WELL, 0.8)) } else if dx < -1.0 || dy < -1.0 { Some((HEDGE, 0.6)) } else if corner { Some((CHERRY, 0.6)) } else if !mid { Some((bed, 0.9)) } else { None } };
                if let Some((k, z)) = pick { let (ox, oy) = if heart && !matches!(k, GRASS | GRASS2 | FLOWERS | POPPIES | WHEAT) { (-dx, -dy) } else { (-dx * 0.2, -dy * 0.2) }; push(out, k, gx + ox + (r(1) - 0.5) * 0.08, gy + oy + (r(2) - 0.5) * 0.08, z * (0.96 + r(6) * 0.08), if matches!(k, BENCH | HEDGE) { if dx.abs() > dy.abs() { 0.9 } else { 0.1 } } else { r(5) }); }
                let used = [(-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)].iter().any(|q| self.taken.contains(&(tile(gx - dx + q.0), tile(gy - dy + q.1)))); if dx > 1.0 && dy > 1.0 && (gi + gj) & 1 == 0 && !used { push(out, LAMP, gx - dx + 1.96, gy - dy + 1.96, 0.95, r(5)); }
                continue; }
            let k = ((y - (c.cy * CH) as f64) * RES as f64) as usize * N + ((x - (c.cx * CH) as f64) * RES as f64) as usize; let k = k.min(N * N - 1) * 4; let (green, sand, rock, snow) = (c.b[k] as f64 / 255.0 / 0.72, c.b[k + 1] as f64 / 255.0, c.b[k + 2] as f64 / 255.0, c.b[k + 3] as f64 / 255.0); let pave = c.a[k + 2]; let g = grove.fbm(x / 13.0, y / 13.0, 3); let p = r(3); let q = r(4); let z = 0.78 + r(6) * 0.44;
            if w > 0.35 { if w < 2.2 && sand < 0.3 && snow < 0.3 && g > 0.05 && p < 0.16 { push(out, LILY, x, y, z, r(5)); } continue; } if w > -0.75 { if road > 0.4 { if sand < 0.4 && snow < 0.4 && p < 0.42 { push(out, REEDS, x, y, z, r(5)); } else if p < 0.55 { push(out, if q < 0.6 { ROCK2 } else { ROCK1 }, x, y, z * 0.8, r(5)); } } continue; } if road < 0.55 || pave > 120 { if road > 0.15 && pave < 90 && p < 0.35 { push(out, if q < 0.7 { GRASS2 } else { FLOWERS }, x, y, 0.75, r(5)); } continue; }
            let town = focus(x, y) < 27.0; let warm = { let u = (x - y) / S2; if u < -34.0 && focus(x, y) < 60.0 { 0.3 } else { 0.0 } } + sand * 0.4;
            // country roads run between planted rows for a while, then through open land
            if road > 0.62 && road < 1.62 && sand < 0.5 && rock < 0.4 && grove.at(x / 37.0 + 5.0, y / 37.0) > 0.04 && (tx + ty * 2).rem_euclid(5) < 2 && r(13) < 0.75 { push(out, if warm > 0.2 { PALM } else if snow > 0.5 { FIR } else { [CYPRESS, BIRCH, OAK2, CHERRY][((grove.at(x / 61.0, y / 61.0 + 9.0) + 1.0) * 2.0) as usize % 4] }, x, y, 0.84 + r(6) * 0.12, r(5)); continue; }
            // woods have an edge, a kind of tree of their own, and glades; outside them stand single trees and thickets
            let (wood, deep) = self.wood(x, y, green, h, town); let brim = smooth(-0.02, 0.09, wood) * (1.0 - deep); let kind = grove.fbm(x / 58.0, y / 58.0 + 200.0, 2) + (h - 1.4) * 0.16 + (r(14) - 0.5) * 0.16; let bank = smooth(-3.4, -1.6, w) * (1.0 - smooth(4.0, 2.0, -self.shelf(x, y)));
            let tree = if rock > 0.5 { let t = smooth(5.2, 2.6, h) * smooth(-0.1, 0.25, g); if p < 0.07 { Some(CRAG) } else if p < 0.15 { Some(ROCK1) } else if p < 0.15 + t * 0.6 { Some(if q < 0.6 { FIR2 } else { FIR }) } else { None } }
                else if snow > 0.5 { let d = deep * 0.8 + brim * 0.25 + 0.03; if p < d { Some(if q < 0.75 { FIRSNOW } else if q < 0.93 { FIR } else { DEAD }) } else if p > 0.985 { Some(ROCK1) } else { None } }
                else if sand > 0.55 { let near = w > -5.5; let oasis = bank * 0.6; if near && p < 0.10 + smooth(0.0, 0.3, g) * 0.5 { Some(if q < 0.8 { PALM } else { BUSH }) } else if p < oasis { Some(PALM) } else if p < 0.02 + smooth(0.1, 0.4, g) * 0.08 { Some(CACTUS) } else if p > 0.975 { Some(ROCK1) } else if p > 0.965 { Some(DEAD) } else { None } }
                else if p < bank * 0.42 && !town { Some(if warm > 0.2 { if q < 0.6 { BAMBOO } else { PALM } } else if q < 0.45 { WILLOW } else if q < 0.7 { BIRCH } else { BUSH }) }
                else if p < deep * 0.86 { Some(if warm > 0.2 { match (q * 10.0) as u32 { 0..=2 => PALM, 3..=5 => BANYAN, 6 | 7 => BAMBOO, 8 => OAK2, _ => BUSH } } else if kind > 0.14 { if q < 0.62 { FIR } else if q < 0.95 { FIR2 } else { LOG } } else if kind < -0.2 { if q < 0.8 { BIRCH } else if q < 0.94 { OAK2 } else { STUMP } } else { match (q * 20.0) as u32 { 0..=8 => OAK, 9..=15 => OAK2, 16 | 17 => BIRCH, 18 => BUSH, _ => if r(7) < 0.5 { STUMP } else { LOG } } }) }
                else if p < brim * 0.40 { Some(if q < 0.42 { BUSH } else if q < 0.55 { HEDGE } else if warm > 0.2 { PALM } else if q < 0.75 { OAK2 } else if q < 0.88 { CHERRY } else { BIRCH }) }
                else if p < 0.008 + if town { 0.05 } else { 0.006 * green } { Some(if warm > 0.2 { if q < 0.5 { BANYAN } else { PALM } } else if q < 0.6 { OAK } else if q < 0.8 { CHERRY } else { CYPRESS }) } else { None };
            if let Some(s) = tree { let foot = match s { CRAG | BANYAN => 2, _ => 1 }; if foot == 2 && (i > 13 || j > 13 || cover(x, y, (2, 2)).any(|t| occ.contains(&t)) || road < 1.4) { continue; } let z = if deep > 0.5 { z * 1.06 } else { z }; push(out, s, x, y, z, r(5)); if spr::sway(s) > 0.4 && r(8) < 0.45 { push(out, GRASS, x + r(9) - 0.5, y + r(10) - 0.5, 0.9, r(11)); } continue; }
            if snow > 0.4 || sand > 0.6 { continue; } let f = bloom.fbm(x / 7.0, y / 7.0, 2); if f > 0.3 && r(12) < 0.5 { push(out, if bloom.at(x / 31.0, y / 31.0) > 0.0 { FLOWERS } else { POPPIES }, x, y, z, r(5)); } else if r(12) < 0.24 + green * 0.42 { push(out, if q < 0.5 { GRASS } else { GRASS2 }, x, y, z, r(5)); } else if r(12) > 0.985 { push(out, ROCK2, x, y, z, r(5)); }
        } }
        fn push(out: &mut Vec<Thing>, s: u16, x: f64, y: f64, size: f64, seed: f64) { let f = matches!(s, CRAG | BANYAN) as u8 + 1; out.push(Thing { s, x, y, z: 0.0, size, flip: seed > 0.5, seed, foot: (f, f), dir: 0 }); }
    }

    // ---- questions the game asks
    pub fn height(&mut self, x: f64, y: f64) -> f64 { let (cx, cy) = chunk_of(x, y); self.chunk(cx, cy).height(x, y) }
    pub fn known(&self, x: f64, y: f64) -> Option<&Rc<Chunk>> { self.chunks.get(&chunk_of(x, y)) }
    pub fn water(&mut self, x: f64, y: f64) -> f64 { let (cx, cy) = chunk_of(x, y); let c = self.chunk(cx, cy); c.sample(&c.water, x, y) }
    pub fn road(&mut self, x: f64, y: f64) -> f64 { let (cx, cy) = chunk_of(x, y); let c = self.chunk(cx, cy); c.sample(&c.road, x, y) }
    /// how high a road runs here: over a bridge it leaves the ground
    pub fn deck(&mut self, x: f64, y: f64) -> f64 { let ls = self.links_near(x, y); for l in &ls { for d in &l.decks { let (x0, x1, y0, y1) = (d.0.min(d.2) - 0.6, d.0.max(d.2) + 0.6, d.1.min(d.3) - 0.6, d.1.max(d.3) + 0.6); if x > x0 && x < x1 && y > y0 && y < y1 { return d.4; } } } self.height(x, y) }
    pub fn roads_near(&mut self, x: f64, y: f64) -> Vec<Seg> { let (t, l) = (self.towns_near(x, y), self.links_near(x, y)); t.iter().flat_map(|t| t.roads.clone()).chain(l.iter().flat_map(|l| l.roads.clone())).collect() }
    pub fn wires_near(&mut self, x: f64, y: f64) -> Vec<Vec<(f64, f64)>> { self.towns_near(x, y).iter().flat_map(|t| t.poles.clone()).filter(|p| p.iter().any(|q| (q.0 - x).hypot(q.1 - y) < 34.0)).collect() }
    /// is the ground here open for the player: dry, off the road, not taken
    pub fn open(&self, x: f64, y: f64) -> bool { if self.taken.contains(&(tile(x), tile(y))) { return false; } if in_keep(x, y, 0.0) { return true; } match self.known(x, y) { Some(c) => c.sample(&c.water, x, y) < -0.3 && c.sample(&c.road, x, y) > 0.1, None => { let g = self.base(x, y); g.water < -0.3 && self.great(x, y) > 0.6 } } }
    /// the nearest open ground where someone could stand
    pub fn open_near(&self, x: f64, y: f64) -> (f64, f64) { let ok = |x: f64, y: f64| !self.taken.contains(&(tile(x), tile(y))) && self.known(x, y).is_none_or(|c| c.wet(x, y) < -0.4 && !c.things.iter().any(|t| (t.foot.0 > 1 || !t.small()) && (t.x - x).abs() < t.foot.0 as f64 / 2.0 + 0.2 && (t.y - y).abs() < t.foot.1 as f64 / 2.0 + 0.2)); for i in 0..60 { let (a, r) = (i as f64 * 2.4, (i as f64).sqrt() * 0.8); let (px, py) = (x + a.cos() * r, y + a.sin() * r); if ok(px, py) { return (px, py); } } (x, y) }
    pub fn forget_far(&mut self, x: f64, y: f64, keep: i32) { let (cx, cy) = chunk_of(x, y); if self.chunks.len() > 1500 { self.chunks.retain(|k, _| (k.0 - cx).abs().max((k.1 - cy).abs()) <= keep); } }

    // ---- what has been painted in
    pub fn seen_at(&self, x: f64, y: f64) -> f64 { self.seen.get(&chunk_of(x, y)).map(|s| s[(tile(y).rem_euclid(CH) * CH + tile(x).rem_euclid(CH)) as usize] as f64 / 255.0).unwrap_or(0.0) }
    /// the wash spreads, a little unevenly
    pub fn spread(&mut self, dt: f64) { for i in 0..self.discs.len() { let d = self.discs[i]; if d.r >= d.to { continue; } let r = (d.r + (d.to - d.r) * dt * 0.55 + dt * 0.5).min(d.to); self.discs[i].r = r; self.stain(d.x, d.y, r); } }
    pub fn stain(&mut self, x: f64, y: f64, r: f64) {
        let n = self.noise(30); let (a, b) = ((tile(x - r) - 1).div_euclid(CH), (tile(x + r) + 1).div_euclid(CH)); let (c, d) = ((tile(y - r) - 1).div_euclid(CH), (tile(y + r) + 1).div_euclid(CH));
        for cx in a..=b { for cy in c..=d { let near = (clamp(x, (cx * CH) as f64, (cx * CH + CH) as f64) - x).hypot(clamp(y, (cy * CH) as f64, (cy * CH + CH) as f64) - y); if near > r + 1.0 { continue; } let s = self.seen.entry((cx, cy)).or_insert_with(|| Box::new([0; 256])); let mut hit = false; for j in 0..CH { for i in 0..CH { let q = &mut s[(j * CH + i) as usize]; if *q == 255 { continue; } let (px, py) = ((cx * CH + i) as f64 + 0.5, (cy * CH + j) as f64 + 0.5); let v = (sat((r + n.at(px / 3.7, py / 3.7) * 1.8 - (px - x).hypot(py - y)) / 2.6) * 255.0) as u8; if v > *q { *q = v; hit = true; } } } if hit { self.fresh.insert((cx, cy)); } } }
    }
    /// explored land in a few characters, for the saved game
    pub fn save_seen(&self) -> String { let mut k: Vec<_> = self.seen.iter().filter(|(_, s)| s.iter().any(|v| *v > 128)).map(|(k, s)| { let mut m = 0u16; for j in 0..4 { for i in 0..4 { if s[(j * 4 + 2) * 16 + i * 4 + 2] > 100 { m |= 1 << (j * 4 + i); } } } (*k, m) }).filter(|q| q.1 > 0).collect(); k.sort(); k.iter().map(|(k, m)| format!("{},{},{:x}", k.0, k.1, m)).collect::<Vec<_>>().join(";") }
    pub fn load_seen(&mut self, t: &str) { for q in t.split(';') { let p: Vec<&str> = q.split(',').collect(); if p.len() != 3 { continue; } let (Ok(cx), Ok(cy), Ok(m)) = (p[0].parse::<i32>(), p[1].parse::<i32>(), u16::from_str_radix(p[2], 16)) else { continue }; for j in 0..4 { for i in 0..4 { if m >> (j * 4 + i) & 1 == 1 { self.stain((cx * CH + i * 4 + 2) as f64, (cy * CH + j * 4 + 2) as f64, 4.2); } } } } }
    /// a number that stands for this stretch of land, to check that a seed always gives the same place
    pub fn sum(&mut self, r: i32) -> u32 { let mut h = 17u32; for cx in -r..r { for cy in -r..r { let c = self.chunk(cx, cy); for v in c.a.iter().chain(&c.b) { h = (h ^ *v as u32).wrapping_mul(16777619); } for t in &c.things { h = (h ^ t.s as u32 ^ ((t.x * 64.0) as i32 as u32) << 8 ^ (t.z * 256.0) as i32 as u32).wrapping_mul(16777619); } } } h }
}
const GATE_: u16 = spr::GATE;
/// marks where the grounds of monuments are staked out, before towns are built
const EDGE: Thing = Thing { s: 0, x: 0.0, y: 0.0, z: 0.0, size: 1.0, flip: false, seed: 0.0, foot: (0, 0), dir: 0 };

impl Chunk {
    fn sample(&self, m: &[f32], x: f64, y: f64) -> f64 { let f = |v: f64, c: i32| clamp((v - (c * CH) as f64) * RES as f64 - 0.5, 0.0, N as f64 - 1.001); let (u, v) = (f(x, self.cx), f(y, self.cy)); let (i, j) = (u as usize, v as usize); let (s, t) = (u - i as f64, v - j as f64); let g = |a: usize, b: usize| m[b * N + a] as f64; lerp(lerp(g(i, j), g(i + 1, j), s), lerp(g(i, j + 1), g(i + 1, j + 1), s), t) }
    pub fn height(&self, x: f64, y: f64) -> f64 { self.sample(&self.h, x, y) }
    pub fn wet(&self, x: f64, y: f64) -> f64 { self.sample(&self.water, x, y) }
    pub fn way(&self, x: f64, y: f64) -> f64 { self.sample(&self.road, x, y) }
}

impl Land for World {
    fn free(&self, x: f64, y: f64, f: (i32, i32)) -> bool { cover(x, y, f).all(|(i, j)| self.open(i as f64 + 0.5, j as f64 + 0.5)) }
    fn hold(&mut self, x: f64, y: f64, f: (i32, i32), on: bool) { for t in cover(x, y, f) { if on { self.taken.insert(t); } else { self.taken.remove(&t); } let k = (t.0.div_euclid(CH), t.1.div_euclid(CH)); if self.chunks.remove(&k).is_some() { self.stale.push(k); } } for t in cover(x, y, (f.0 + 2, f.1 + 2)) { let k = (t.0.div_euclid(CH), t.1.div_euclid(CH)); if self.chunks.remove(&k).is_some() { self.stale.push(k); } } }
    fn paint(&mut self, x: f64, y: f64, r: f64, now: bool) { match self.discs.iter_mut().find(|d| d.x == x && d.y == y) { Some(d) => { d.to = d.to.max(r); if now { d.r = d.to; } } None => self.discs.push(Disc { x, y, r: if now { r } else { 0.0 }, to: r }) } if now { self.stain(x, y, r); } }
    fn wipe(&mut self) { self.discs.clear(); }
}
