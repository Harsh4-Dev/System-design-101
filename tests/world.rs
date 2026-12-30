//! The land: the same for the same seed, joined up, dry where the story needs it, and quick to make.
use inkwork::{spr, story::*, util::hash, world::*};
use std::collections::{HashMap, HashSet, VecDeque};
fn mk(s: &str) -> World { World::new(hash(&format!("{s}/land")), hash(&format!("{s}/town")), hash(&format!("{s}/green"))) }
const SEEDS: [&str; 12] = ["silver-arch-1983", "moss-harbour-2210", "heron-gate-7741", "a", "quiet-tide-5002", "plum-tower-8126", "ember-mist-3340", "cloud-bell-9001", "42", "willow-reed-1111", "copper-dusk-6204", "river-wire-4817"];

#[test]
fn a_seed_is_a_place() { let a = mk("silver-arch-1983").sum(4); let mut w = mk("silver-arch-1983"); for c in [(3, 3), (-4, 2), (0, 0), (2, -4)] { w.chunk(c.0, c.1); } assert_eq!(a, w.sum(4), "the order it is walked in changed it"); assert_ne!(a, mk("moss-harbour-2210").sum(4)); }
#[test]
fn the_story_has_dry_open_ground() {
    let mut bad = vec![];
    for s in SEEDS { let mut w = mk(s); for (n, k) in KEEP.iter().enumerate() { let mut x = k.0 + 0.5; while x < k.2 { let mut y = k.1 + 0.5; while y < k.3 { let (h, wt) = (w.height(x, y), w.water(x, y)); if wt > -0.5 || !w.free(x, y, (1, 1)) || !(0.0..0.4).contains(&h) { bad.push(format!("{s} town {n} at {x},{y}: water {wt:.1} height {h:.2}")); } y += 1.0; } x += 1.0; } } }
    assert!(bad.is_empty(), "{} bad\n{}", bad.len(), bad[..bad.len().min(12)].join("\n"));
}
#[test]
fn one_land_joined_by_roads() { // from the first town one can drive to both far coasts
    for s in SEEDS { let mut w = mk(s); let mut seen = HashSet::from([(-12i32, 8i32)]); let mut q = VecDeque::from([(-12, 8)]); let segs = { let mut v = w.roads_near(0.0, 0.0); v.extend(w.roads_near(60.0, -40.0)); v.extend(w.roads_near(-60.0, 40.0)); v }; let on = |x: i32, y: i32| segs.iter().any(|g| { let (dx, dy) = (g.b.0 - g.a.0, g.b.1 - g.a.1); let t = (((x as f64 - g.a.0) * dx + (y as f64 - g.a.1) * dy) / (dx * dx + dy * dy).max(1e-9)).clamp(0.0, 1.0); (x as f64 - g.a.0 - t * dx).hypot(y as f64 - g.a.1 - t * dy) < 0.72 }); while let Some((x, y)) = q.pop_front() { for (a, b) in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)] { if i32::abs(a) < 90 && i32::abs(b) < 90 && on(a, b) && seen.insert((a, b)) { q.push_back((a, b)); } } } assert!(seen.contains(&(48, -43)) && seen.contains(&(-48, 42)), "{s}: the coasts are cut off"); for p in seen { let (x, y) = (p.0 as f64, p.1 as f64); assert!(w.water(x, y) < 0.4 || w.deck(x, y) > 0.8, "{s}: the road is under water at {p:?}"); } }
}
#[test]
fn full_of_things() {
    let mut all: HashMap<u16, u32> = HashMap::new(); for s in &SEEDS[..3] { let mut w = mk(s); let mut n = 0; for cx in -12..12 { for cy in -12..12 { let c = w.chunk(cx, cy); n += c.things.len(); for t in &c.things { *all.entry(t.s).or_default() += 1; assert!(t.z.is_finite() && t.z < 14.0); } } } println!("{s}: {n} things"); assert!(n > 20000, "{s} has only {n} things"); }
    let mut v: Vec<_> = all.iter().collect(); v.sort_by(|a, b| b.1.cmp(a.1)); println!("{}", v.iter().map(|(s, n)| format!("{} {n}", spr::name(**s))).collect::<Vec<_>>().join(", ")); let lost: Vec<_> = spr::WONDERS.iter().filter(|w| !all.contains_key(&w.0)).map(|w| w.1).collect(); assert!(lost.len() < 3, "never seen: {lost:?}");
}
#[test]
fn no_pole_where_it_does_not_belong() { // lamps and telegraph poles stand beside the ways: never on a road, in water, inside a house or in the middle of a lawn
    let mut bad = vec![]; for s in SEEDS { let mut w = mk(s); let roads: Vec<_> = [(0.0, 0.0), (60.0, -40.0), (-60.0, 40.0)].iter().flat_map(|p| w.roads_near(p.0, p.1)).collect(); for cx in -8..8 { for cy in -8..8 { let c = w.chunk(cx, cy); for t in c.things.iter().filter(|t| matches!(spr::name(t.s), "lamp" | "pole")) {
        let (x, y, what) = (t.x, t.y, spr::name(t.s)); if w.water(x, y) > -0.2 { bad.push(format!("{s}: {what} in the water at {x:.1},{y:.1}")); }
        if let Some(g) = roads.iter().find(|g| { let (dx, dy) = (g.b.0 - g.a.0, g.b.1 - g.a.1); let u = (((x - g.a.0) * dx + (y - g.a.1) * dy) / (dx * dx + dy * dy).max(1e-9)).clamp(0.0, 1.0); (x - g.a.0 - u * dx).hypot(y - g.a.1 - u * dy) < g.w - 0.05 }) { bad.push(format!("{s}: {what} on a road at {x:.1},{y:.1} ({:?} to {:?}, half width {:.2})", g.a, g.b, g.w)); }
        if let Some((edge, dx, dy)) = lawn(x, y) { if edge > 0.0 && dx.abs().min(dy.abs()) < 0.9 && dx.abs().max(dy.abs()) < 1.2 { bad.push(format!("{s}: {what} in the middle of a lawn at {x:.1},{y:.1}")); } }
        for o in c.things.iter().filter(|o| o.foot.0 > 1 && o.foot.1 > 1) { if (x - o.x).abs() < o.foot.0 as f64 / 2.0 - 0.3 && (y - o.y).abs() < o.foot.1 as f64 / 2.0 - 0.3 { bad.push(format!("{s}: {what} inside {} at {x:.1},{y:.1}", spr::name(o.s))); } }
    } } } }
    assert!(bad.is_empty(), "{} bad\n{}", bad.len(), bad[..bad.len().min(14)].join("\n"));
}
#[test]
fn no_lamp_in_front_of_a_machine() { // where a machine is built, the lamp of that lawn goes
    use inkwork::story::Land; let mut w = mk("silver-arch-1983"); let lamps = |w: &mut World| { let mut v = vec![]; for i in -5..=5 { for j in -5..=5 { let c = w.chunk(i, j); v.extend(c.things.iter().filter(|t| spr::name(t.s) == "lamp").filter_map(|t| lawn(t.x, t.y).map(|l| (((t.x - l.1) * 2.0).round() / 2.0, ((t.y - l.2) * 2.0).round() / 2.0)))); } } v };
    let v = lamps(&mut w); assert!(v.len() > 5, "only {} lamps by the lawns", v.len()); for (x, y) in v.iter().take(12) { w.hold(*x, *y, (2, 2), true); assert!(!lamps(&mut w).contains(&(*x, *y)), "a lamp stands before the machine at {x},{y}: {:?}", { let mut o = vec![]; for i in -5..=5 { for j in -5..=5 { let c = w.chunk(i, j); o.extend(c.things.iter().filter(|t| spr::name(t.s) == "lamp" && (t.x - x).hypot(t.y - y) < 4.0).map(|t| (t.x, t.y, t.size, c.roads.len()))); } } o }); }
}
#[test]
fn quick() { // the middle time, so that other work on the computer does not count
    let mut w = mk("silver-arch-1983"); let mut v = vec![]; for cx in -10..10 { for cy in -10..10 { let t = std::time::Instant::now(); w.chunk(cx, cy); v.push(t.elapsed().as_secs_f64() * 1000.0); } } v.sort_by(f64::total_cmp); let ms = v[v.len() / 2]; println!("{ms:.2} ms a chunk"); assert!(ms < 12.0, "{ms} ms a chunk"); }
#[test]
fn exploring_is_remembered() { let mut w = mk("a"); w.stain(5.0, 5.0, 20.0); let s = w.save_seen(); let mut v = mk("a"); v.load_seen(&s); assert!(v.seen_at(5.5, 5.5) > 0.9 && v.seen_at(60.0, 5.0) < 0.1); }
/// writes maps to look at: cargo test --test world -- --ignored. MAP=seed,middle x,middle y,chunks each way,pixels per tile
#[test]
#[ignore]
fn draw() {
    let e = std::env::var("MAP").unwrap_or("silver-arch-1983,0,0,16,2".into()); let q: Vec<&str> = e.split(',').collect(); let f = |i: usize| q[i].parse::<i32>().unwrap(); let (ox, oy, r, z) = (f(1), f(2), f(3), f(4) as usize); let mut w = mk(q[0]); let side = r as usize * 2 * 16 * z; let mut p = vec![255f32; side * side];
    for cy in -r..r { for cx in -r..r { let c = w.chunk(ox + cx, oy + cy); let (px, py) = ((cx + r) as usize * 16 * z, (cy + r) as usize * 16 * z); for j in 0..16 * z { for i in 0..16 * z {
        let (gx, gy) = ((i as f64 + 0.5) / z as f64 * RES as f64, (j as f64 + 0.5) / z as f64 * RES as f64); let k = (gy as usize).min(N - 1) * N + (gx as usize).min(N - 1); let (a, b) = (&c.a[k * 4..k * 4 + 4], &c.b[k * 4..k * 4 + 4]); let (kx, ky) = ((k % N).min(N - 3), (k / N).min(N - 3)); let h = c.h[ky * N + kx]; let (dx, dy) = ((c.h[ky * N + kx + 2] - h) * 2.0, (c.h[(ky + 2) * N + kx] - h) * 2.0); let sh = ((0.75 - dx * 0.62 - dy * 0.42) / (1.0 + dx * dx + dy * dy).sqrt()).clamp(0.1, 1.25);
        let v = if a[0] > 128 { (150.0 - (a[0] - 128) as f32 * 0.75).max(60.0) } else if a[1] > 128 { 252.0 } else { (225.0 - b[0] as f32 * 0.12 + b[3] as f32 * 0.12 + b[1] as f32 * 0.09 - b[2] as f32 * 0.15 - a[2] as f32 * 0.1 - if a[3] > 128 { 18.0 } else { 0.0 }) * (0.25 + sh) }; let edge = a[0] > 118 && a[0] < 132; p[(py + j) * side + px + i] = if edge { v * 0.55 } else { v }; } }
    } }
    for cy in -r..r { for cx in -r..r { let c = w.chunk(ox + cx, oy + cy); for t in &c.things { let (x, y) = ((t.x - ((ox - r) * 16) as f64) * z as f64, (t.y - ((oy - r) * 16) as f64) * z as f64); let big = t.foot.0.max(t.foot.1) > 1 && !matches!(t.s, spr::CRAG | spr::BANYAN); let (rx, ry) = if big { (t.foot.0 as f64 * z as f64 / 2.0, t.foot.1 as f64 * z as f64 / 2.0) } else { let k = if t.small() { 0.22 } else { 0.52 } * z as f64; (k, k) }; let tone = if big { 0.12 } else if t.small() { 0.86 } else { 0.42 }; for j in (y - ry) as i32..=(y + ry) as i32 { for i in (x - rx) as i32..=(x + rx) as i32 { if i < 0 || j < 0 || i >= side as i32 || j >= side as i32 { continue; } let (u, v) = (i as f64 + 0.5 - x, j as f64 + 0.5 - y); if big && (u.abs() > rx || v.abs() > ry) || !big && u.hypot(v) > rx.max(0.5) { continue; } let q = &mut p[j as usize * side + i as usize]; let lit = if big { if u + v < -1.0 { 0.45 } else { 0.0 } } else if u + v < -rx * 0.4 { 0.18 } else { 0.0 }; *q *= tone + lit; } } } } }
    let mut o = format!("P5 {side} {side} 255\n").into_bytes(); o.extend(p.iter().map(|v| v.clamp(0.0, 255.0) as u8)); std::fs::write(format!("build/map-{}-{ox}-{oy}-{r}.pgm", q[0]), o).unwrap();
}
/// where the time of one chunk goes: cargo test --release --test world -- --ignored cost --nocapture
#[test]
#[ignore]
fn cost() {
    let mut w = mk("quiet-river-77"); let mut v = vec![]; for cx in -14..14 { for cy in -14..14 { let t = std::time::Instant::now(); w.chunk(cx, cy); v.push((t.elapsed().as_secs_f64() * 1000.0, cx, cy)); } } let sum: f64 = v.iter().map(|q| q.0).sum(); println!("first pass {:.2} ms a chunk", sum / v.len() as f64); v.sort_by(|a, b| b.0.total_cmp(&a.0)); println!("slowest {:?}", &v[..12]); println!("median {:.2}", v[v.len() / 2].0);
    let t = std::time::Instant::now(); let mut s = 0.0; for i in 0..100000 { let (x, y) = ((i % 317) as f64 * 1.3 - 200.0, (i / 317) as f64 * 1.3 - 200.0); s += w.base(x, y).h; } println!("base {:.2} us ({s:.1})", t.elapsed().as_secs_f64() * 10.0);
    let q = inkwork::util::Noise(7); let t = std::time::Instant::now(); let mut s = 0.0; for i in 0..1000000 { s += q.at(i as f64 * 0.37, i as f64 * 0.11); } println!("noise {:.1} ns ({s:.1})", t.elapsed().as_secs_f64() * 1000.0);
}
