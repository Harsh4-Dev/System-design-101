//! Plays every chapter without a screen. Each task must be impossible to skip, possible to do, and must really fix what
//! it says it fixes: a goal is unmet before its fix and met after it.
use inkwork::{data, json::Json, kinds::{def, Kind}, story::*};
use std::collections::HashSet;

/// the flat ground of the story: only machines take up room
#[derive(Default)]
struct Flat(HashSet<(i32, i32)>);
fn tiles(x: f64, y: f64, f: (i32, i32)) -> Vec<(i32, i32)> { let (a, b) = ((x - f.0 as f64 / 2.0).round() as i32, (y - f.1 as f64 / 2.0).round() as i32); (0..f.0).flat_map(|i| (0..f.1).map(move |j| (a + i, b + j))).collect() }
impl Land for Flat { fn free(&self, x: f64, y: f64, f: (i32, i32)) -> bool { tiles(x, y, f).iter().all(|t| !self.0.contains(t)) } fn hold(&mut self, x: f64, y: f64, f: (i32, i32), on: bool) { for t in tiles(x, y, f) { if on { self.0.insert(t); } else { self.0.remove(&t); } } } }

fn run(g: &mut Game, s: f64) { for _ in 0..(s * 15.0) as i32 { g.sim.step(1.0 / 15.0); } }
fn line(g: &Game) -> String { let m = &g.sim.m; format!("rps {:.0} p50 {:.0} p95 {:.0} err {:.1}% cost {} hit {:.0} back {:.0} {}", m.want, m.p50, m.p95, m.err * 100.0, m.cost, m.hit * 100.0, g.sim.backlog, m.why) }
fn part(kind: &str, path: &str) -> bool { let k = match kind { "home2" | "office" | "mobile" => "home", k => k }; let mut p = data::library().get(k); for q in path.split('/').skip(1) { p = p.get("parts").get(q); } !p.null() }

#[test]
fn every_chapter_can_be_played() {
    let mut bad: Vec<String> = vec![]; let mut g = Game::new(Box::new(Flat::default())); let mut st = Story::new(); let mut n = 0; let loud = std::env::var("LOUD").is_ok();
    macro_rules! fail { ($at:expr, $($m:tt)*) => { bad.push(format!("{}: {}", $at, format!($($m)*))) } }
    for ci in 0..data::chapters().arr().len() {
        st.start(&mut g, ci, 0, None);
        for i in 0..chapter(ci).get("steps").arr().len() {
            if i > 0 { st.enter(&mut g, i); } n += 1; let s = st.step(); let text = s.get("t").opt().unwrap_or(s.get("ask").at(0).str()); let at = format!("{}.{} {}", ci + 1, i + 1, text.chars().take(40).collect::<String>());
            if text.is_empty() || text.chars().count() > 240 { fail!(at, "text is {} long", text.len()); }
            for e in g.events.drain(..) { if let Event::Moved(id) = e { fail!(at, "{id} had no room"); } }
            for (a, b) in pairs(s.get("link")) { if g.sim.get(a).is_none() || g.sim.get(b).is_none() { fail!(at, "no {a}-{b}"); } }
            if let Some(l) = s.get("look").opt() { match st.node(&g, l) { Some(m) => if !part(m.kind.id(), l) { fail!(at, "no part {l}") }, None => fail!(at, "nothing to look into for {l}") } if !g.can.look { fail!(at, "cannot look"); } }
            if let Some(c) = s.get("code").opt() { if data::challenge(c).is_none() { fail!(at, "no exercise {c}"); } }
            let pick = |g: &Game, st: &Story, p: &Json, bad: &mut Vec<String>| { let Some(m) = g.sim.get(p.at(0).str()) else { bad.push(format!("{at}: pick has no machine")); return }; let k = p.at(1).str(); if !st.is_open(m.kind, k) { bad.push(format!("{at}: {k} is not open")); } match def(m.kind).groups.iter().find(|q| q.key == k) { None => bad.push(format!("{at}: no option {k}")), Some(q) => if p.at(2).str() != "*" { for o in p.at(2).str().split('|') { if !q.opts.iter().any(|x| x.id == o) { bad.push(format!("{at}: no choice {o}")); } if o == m.cfg.get(k) { bad.push(format!("{at}: {k} is {o} already")); } } } } };
            if s.has("pick") { pick(&g, &st, s.get("pick"), &mut bad); } if !st.reads() && !s.has("ask") && !s.has("goal") && !s.has("wait") && st.done(&g) { fail!(at, "done before anything was done"); }
            if s.has("goal") {
                let goal = s.get("goal").str(); run(&mut g, 9.0); if loud { println!("{at}\n   before {}", line(&g)); } if st.met(&g, goal) && !s.has("watch") { fail!(at, "“{goal}” is met before the fix: {}", line(&g)); }
                for f in s.get("fix").arr() { if f.has("pick") { pick(&g, &st, f.get("pick"), &mut bad); } for p in many(f.get("put")) { if !st.kinds(&g).contains(&Kind::parse(p.at(0).str()).unwrap()) { fail!(at, "{} is not on the shelf", p.at(0).str()); } } st.effects(&mut g, f); st.solve(&mut g, f, false); }
                let hold = s.get("hold").num_or(3.0); let (mut ok, mut t) = (0.0, 0.0); while ok < hold && t < 40.0 { run(&mut g, 0.5); t += 0.5; st.holds(&g, &mut ok, 0.5); } if ok < hold { fail!(at, "“{goal}” is not met after the fix: {}", line(&g)); } if loud { println!("   after  {} in {t} s", line(&g)); }
            } else { st.solve(&mut g, s, false); for (a, b) in pairs(s.get("auto")).into_iter().chain(pairs(s.get("wire"))) { if !g.sim.linked(a, b) { fail!(at, "{a}-{b} did not join"); } } if g.sim.rps > 0.0 { run(&mut g, s.get("wait").num_or(5.0)); } if loud { println!("{at}\n   {}", line(&g)); } }
            if !s.has("ask") && !st.reads() && !s.has("goal") && !s.has("wait") && !st.done(&g) { fail!(at, "cannot be finished"); }
        }
    }
    assert!(bad.is_empty(), "{} problems in {n} steps\n{}", bad.len(), bad.join("\n")); println!("{n} steps, no problems");
}
#[test]
fn a_saved_game_comes_back() { let mut g = Game::new(Box::new(Flat::default())); let mut st = Story::new(); st.start(&mut g, 8, 2, None); let a = g.sim.save().write(); let j = Json::parse(&a).unwrap(); st.start(&mut g, 8, 2, Some(&j)); let b = g.sim.save().write(); let at = a.bytes().zip(b.bytes()).position(|(x, y)| x != y); assert!(a == b, "differs at {at:?}: {} | {}", &a[at.unwrap().saturating_sub(30)..][..90], &b[at.unwrap().saturating_sub(30)..][..90]); }
