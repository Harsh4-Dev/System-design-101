//! The moving parts obey the laws they claim to.
use inkwork::{physics::*, util::hash, world::*};
fn world() -> World { World::new(hash("p/land"), hash("p/town"), hash("p/green")) }
#[test]
fn a_rope_hangs_as_a_rope_does() { let mut r = Rope::new([0.0, 0.0, 3.0], [6.0, 0.0, 3.0], 13, 0.05); let l = r.length(); for _ in 0..1800 { r.step(1.0 / 60.0, (0.0, 0.0), None); } assert!((r.length() / l - 1.0).abs() < 0.02, "stretched to {}", r.length() / l); let low = r.p[6][2]; assert!(low < 2.4 && low > 1.8, "lowest at {low}"); for i in 0..6 { assert!((r.p[i][2] - r.p[12 - i][2]).abs() < 0.03, "lopsided"); } assert!(r.still < 0.02, "still moving at {}", r.still); // a chain: height over the lowest point follows cosh
    let a = { let (mut lo, mut hi) = (0.2, 60.0); for _ in 0..80 { let a = (lo + hi) / 2.0; if a * ((3.0f64 / a).cosh() - 1.0) > 3.0 - low { lo = a } else { hi = a } } lo }; for q in &r.p { let want = low + a * (((q[0] - 3.0) / a).cosh() - 1.0); assert!((q[2] - want).abs() < 0.06, "{} is not on the chain curve {want}", q[2]); } }
#[test]
fn a_drop_lands_and_settles() { let mut f = Fall::from(1.5); let (mut t, mut top, mut hits) = (0.0, 0.0f64, 0); while !f.done() && t < 5.0 { if f.step(1.0 / 60.0) { hits += 1; } if f.hit { top = top.max(f.z); } t += 1.0 / 60.0; } assert!(hits == 1 && t < 2.2 && top < 0.25, "{hits} hits, {t} s, bounced to {top}"); }
#[test]
fn a_swing_keeps_time() { let mut s = Swing { a: 0.1, v: 0.0 }; let l = 1.2; let mut cross = vec![]; for i in 0..6000 { let was = s.a; s.step(1.0 / 600.0, l, 0.0); if was > 0.0 && s.a <= 0.0 { cross.push(i as f64 / 600.0); } } let period = cross[1] - cross[0]; let want = std::f64::consts::TAU * (l / G).sqrt(); assert!((period / want - 1.0).abs() < 0.03, "period {period}, a pendulum has {want}"); }
#[test]
fn rings_spread_and_die() { let mut p = Pond::default(); p.centre(0.0, 0.0); p.poke(0.0, 0.0, 1.0, 0.2); for _ in 0..40 { p.step(1.0 / 60.0); } let out = (0..12).map(|i| p.at(i as f64, 0.0).abs()).enumerate().max_by(|a, b| a.1.total_cmp(&b.1)).unwrap(); assert!(out.0 >= 2, "the ring has not moved: {out:?}"); for _ in 0..1500 { p.step(1.0 / 60.0); } assert!(p.live < 0.002, "still {}", p.live); }
#[test]
fn nobody_drives_through_anybody() {
    let mut w = world(); w.stain(0.0, 8.0, 60.0); for cx in -4..4 { for cy in -4..4 { w.chunk(cx, cy); } } let mut l = Life::new(4); let (mut most, mut close, mut n, mut fast) = (0, 0, 0, 0.0f64);
    for i in 0..60 * 60 { l.gather(&mut w, 0.0, 4.0, 1.0 / 60.0, 0.5); l.step(&mut w, 1.0 / 60.0); most = most.max(l.movers.len()); if i > 600 && i % 20 == 0 { let c: Vec<_> = l.movers.iter().filter(|m| m.what == Go::Drive && m.fade > 0.9).collect(); for a in 0..c.len() { fast = fast.max(c[a].v); for b in 0..a { n += 1; if (c[a].x - c[b].x).hypot(c[a].y - c[b].y) < 0.2 && (c[a].a - c[b].a).cos() > 0.7 { close += 1; } } } } for m in &l.movers { assert!(m.x.is_finite() && m.z.is_finite() && m.z.abs() < 12.0); } }
    println!("{most} on the move, {close} of {n} pairs overlap, fastest {fast:.2}"); assert!(most > 40, "only {most} moving"); assert!((close as f64) < n as f64 * 0.01, "{close} of {n} pairs drive inside each other"); assert!(fast * 18.0 < 45.0, "{} km/h in town", fast * 18.0);
}
#[test]
fn the_train_keeps_together() { let mut w = world(); let mut l = Life::new(1); let mut far = 0.0f64; for _ in 0..60 * 90 { l.step(&mut w, 1.0 / 60.0); for q in l.train.d.windows(2) { far = far.max((q[0] - q[1] - 1.42).abs()); } } assert!(far < 0.2, "a coupling stretched by {far}"); assert!(l.train.d.iter().all(|d| *d > 0.0 && *d < 90.0)); }
#[test]
fn the_engineer_stays_dry() { let mut w = world(); let mut l = Life::new(1); for i in 0..60 * 40 { let a = (i / 300) as f64 * 0.9; l.walk(&mut w, 1.0 / 60.0, (a.cos(), a.sin()), &|_, _| false); let m = &l.me; assert!(w.known(m.x, m.y).is_none_or(|c| c.wet(m.x, m.y) < 0.1) || w.deck(m.x, m.y) > 0.7, "in the water at {}, {}", m.x, m.y); } }
#[test]
fn faces_the_way_it_goes() {
    use std::f64::consts::*; let looks = |k: usize| { let t = k as f64 * TAU / 8.0; (t.sin(), t.cos()) };    // as the pictures were drawn: 0 looks along +y, 2 along +x
    for i in 0..64 { let a = i as f64 * TAU / 64.0 - PI; let (x, y) = looks(facing(a, 8)); assert!(x * a.cos() + y * a.sin() > 0.92, "a turn of {a:.2} shows picture {}", facing(a, 8)); }
    // everybody in the streets, and the train both ways
    let mut w = world(); w.stain(0.0, 8.0, 60.0); for cx in -4..4 { for cy in -4..4 { w.chunk(cx, cy); } } let mut l = Life::new(1); let (mut seen, mut wrong) = (0, 0); for i in 0..60 * 60 { l.gather(&mut w, 0.0, 8.0, 1.0 / 60.0, 0.5); let was: Vec<_> = l.movers.iter().map(|m| (m.seed, m.x, m.y)).collect(); l.step(&mut w, 1.0 / 60.0); if i % 7 != 0 { continue; } for m in l.movers.iter().filter(|m| matches!(m.what, Go::Walk | Go::Drive | Go::Float) && m.v > 0.15) { let Some(o) = was.iter().find(|o| o.0 == m.seed) else { continue }; let (dx, dy) = (m.x - o.1, m.y - o.2); let d = dx.hypot(dy); if d < 1e-4 || d > 0.2 { continue; } let (x, y) = looks(Life::picture(m).1); seen += 1; if (x * dx + y * dy) / d < 0.2 { wrong += 1; } } }
    println!("{wrong} of {seen} wrong"); assert!(seen > 2000, "only {seen} looked at"); assert!((wrong as f64) < seen as f64 * 0.03, "{wrong} of {seen} go backwards or sideways");
    for _ in 0..60 * 90 { let was = l.train.d[0]; l.step(&mut w, 1.0 / 60.0); let v = (l.train.d[0] - was) * 60.0; if v.abs() < 0.3 { continue; } let c = l.cars(); let lead = if v > 0.0 { c[0] } else { c[c.len() - 1] }; assert!(lead.3.cos() * v > 0.0 && lead.0 == inkwork::spr::LOCO, "the engine in front looks back"); }
}
#[test]
fn calm_after_hours() { // water and trees follow the way the air has come; it must not leap, however long the game has been running
    let mut w = Wind::new(5); w.step(1.0 / 60.0); let worst = |w: &mut Wind| { let mut v = 0.0f64; for _ in 0..60 * 120 { let (g, a) = (w.gone, w.at(12.0, -7.0)); w.step(1.0 / 60.0); let b = w.at(12.0, -7.0); v = v.max((w.gone.0 - g.0).hypot(w.gone.1 - g.1) * 60.0).max((b.0 - a.0).hypot(b.1 - a.1) * 6.0); } v };
    let first = worst(&mut w); for _ in 0..3600 * 4 * 10 { w.step(0.1); } let last = worst(&mut w); println!("{first:.3} at first, {last:.3} after four hours"); assert!(first < 1.3 && last < 1.3, "{first} at first, {last} after four hours");
    for (n, s) in [("land.frag", include_str!("../src/shaders/land.frag")), ("land.vert", include_str!("../src/shaders/land.vert")), ("spr.vert", include_str!("../src/shaders/spr.vert")), ("spr.frag", include_str!("../src/shaders/spr.frag")), ("mark.vert", include_str!("../src/shaders/mark.vert")), ("page.frag", include_str!("../src/shaders/page.frag"))] { let s: String = s.chars().filter(|c| !c.is_whitespace()).collect(); assert!(!s.contains("uWind*uTime") && !s.contains("uTime*uWind"), "{n} multiplies the clock with the wind"); }
}
