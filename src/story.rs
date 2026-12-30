//! Plays the chapters. A step is plain data: a line of text, at most one thing to do, and what changes when it starts.
use crate::data;
use crate::json::Json;
use crate::kinds::{def, Kind};
use crate::sim::{Node, Sim};
use std::collections::HashSet;

/// words split by spaces
pub fn list(j: &Json) -> Vec<&str> { j.str().split_whitespace().collect() }
pub fn pairs(j: &Json) -> Vec<(&str, &str)> { list(j).into_iter().filter_map(|p| p.split_once('-')).collect() }
/// one entry or a list of them, always as a list
pub fn many(j: &Json) -> &[Json] { match j { Json::Arr(a) if a.first().is_some_and(|f| matches!(f, Json::Arr(_))) => a, Json::Arr(_) => std::slice::from_ref(j), _ => &[] } }

/// what the story needs from the land: where things fit, and what gets painted in
pub trait Land {
    fn free(&self, x: f64, y: f64, foot: (i32, i32)) -> bool;
    fn hold(&mut self, x: f64, y: f64, foot: (i32, i32), on: bool);
    fn paint(&mut self, _x: f64, _y: f64, _r: f64, _now: bool) {}
    fn wipe(&mut self) {}
}
pub fn snap(x: f64, y: f64, foot: (i32, i32)) -> (f64, f64) { let f = |v: f64, n: i32| if n % 2 != 0 { (v - 0.5).round() + 0.5 } else { v.round() }; (f(x, foot.0), f(y, foot.1)) }
/// the nearest free place
pub fn spot(land: &dyn Land, x: f64, y: f64, foot: (i32, i32)) -> (f64, f64) {
    let p = snap(x, y, foot); if land.free(p.0, p.1, foot) { return p; } let mut best = p; let mut low = 1e9;
    for r in 1..12 { for dx in -r..=r { for dy in -r..=r { if (dx as i32).abs().max((dy as i32).abs()) != r { continue; } let q = (p.0 + dx as f64, p.1 + dy as f64); let d = (dx as f64).hypot(dy as f64); if d < low && land.free(q.0, q.1, foot) { low = d; best = q; } } } if low < 1e9 { break; } }
    best
}

#[derive(Clone, Default, Debug)]
pub struct Can { pub wire: bool, pub cut: bool, pub look: bool, pub load: bool, pub free: bool }
#[derive(Clone, Debug)]
pub struct Talk { pub a: String, pub b: String, pub every: f64, pub loss: f64, pub shape: u8, pub due: f64, pub flip: bool }
/// something the screen should react to
#[derive(Clone, Debug, PartialEq)]
pub enum Event { Step, End(usize), Put(String), Look(f64, f64, f64), Linked, Moved(String), Drop(String) }

pub struct Game { pub sim: Sim, pub land: Box<dyn Land>, pub can: Can, pub talks: Vec<Talk>, pub events: Vec<Event> }
impl Game {
    pub fn new(land: Box<dyn Land>) -> Self { Game { sim: Sim::new(), land, can: Can::default(), talks: vec![], events: vec![] } }
    pub fn put(&mut self, kind: Kind, x: f64, y: f64, cfg: &Json, id: Option<&str>) -> String { let foot = def(kind).foot; let want = snap(x, y, foot); let (a, b) = spot(&*self.land, x, y, foot); let i = self.sim.add(kind, a, b, cfg, id); self.land.hold(a, b, foot, true); let id = self.sim.nodes[i].id.clone(); if want != (a, b) { self.events.push(Event::Moved(id.clone())); } id }
    pub fn drop(&mut self, id: &str) { let Some(n) = self.sim.get(id) else { return }; let (x, y, f) = (n.x, n.y, n.foot()); self.land.hold(x, y, f, false); self.sim.remove(id); self.events.push(Event::Drop(id.into())); }
    pub fn link(&mut self, a: &str, b: &str) -> bool { let l = self.sim.link(a, b, None); if l { self.events.push(Event::Linked); } l }
    pub fn clear(&mut self) { for id in self.sim.nodes.iter().map(|n| n.id.clone()).collect::<Vec<_>>() { self.drop(&id); } self.talks.clear(); }
}

pub struct Story { pub ch: usize, pub i: usize, pub dials: Vec<String>, pub open: HashSet<String>, pub gives: Vec<String>, pub visited: HashSet<String>, pub t: f64, pub held: f64, pub quiet: bool, pub answered: bool, pub solved: bool, was: String, pub leave: Option<f64>, pub live: bool, /* the teacher is still talking */ pub hold: bool, fixed: HashSet<String> }
impl Default for Story { fn default() -> Self { Self::new() } }

pub fn chapter(c: usize) -> &'static Json { data::chapters().at(c) }
pub fn step(c: usize, i: usize) -> &'static Json { chapter(c).get("steps").at(i) }
pub fn is_free(c: usize) -> bool { chapter(c).get("free").yes() }
/// far coasts sit further out than the old map had them, with room for a sea between
pub fn place(x: f64, y: f64) -> (f64, f64) { if x > 20.0 && y < -20.0 { (x + 12.0, y - 12.0) } else if x < -20.0 && y > 20.0 { (x - 12.0, y + 12.0) } else { (x, y) } }

impl Story {
    pub fn new() -> Self {
        let mut fixed = HashSet::new();
        for c in data::chapters().arr() { if c.get("free").yes() { continue; } for s in c.get("steps").arr() { for q in std::iter::once(s).chain(s.get("fix").arr()) { for p in many(q.get("add")).iter().chain(many(q.get("put"))) { fixed.insert(p.at(1).str().to_string()); } for k in ["link", "auto", "wire"] { for (a, b) in pairs(q.get(k)) { fixed.insert(format!("{a}-{b}")); fixed.insert(format!("{b}-{a}")); } } } } }
        Story { ch: 0, i: 0, dials: vec![], open: HashSet::new(), gives: vec![], visited: HashSet::new(), t: 0.0, held: 0.0, quiet: false, answered: false, solved: false, was: String::new(), leave: None, live: false, hold: false, fixed }
    }
    pub fn step(&self) -> &'static Json { step(self.ch, self.i) }
    pub fn free(&self) -> bool { is_free(self.ch) }
    /// begin a chapter; everything before it is built at once
    pub fn start(&mut self, g: &mut Game, ch: usize, i: usize, saved: Option<&Json>) {
        self.quiet = true; self.live = true; self.leave = None; g.clear(); g.sim.reset(); g.can = Can::default(); self.dials.clear(); self.open.clear(); self.gives.clear(); g.land.wipe();
        if is_free(ch) { for c in 0..16 { for s in chapter(c).get("steps").arr() { for o in list(s.get("open")) { self.open.insert(o.into()); } Self::can(g, s); } } self.dials = ["rps", "p95", "err", "cost"].map(String::from).to_vec(); } else { for c in 0..ch { for s in chapter(c).get("steps").arr() { self.effects(g, s); self.solve(g, s, true); } } }
        for k in 0..i { self.effects(g, step(ch, k)); self.solve(g, step(ch, k), true); } self.ch = ch;
        if let Some(s) = saved { for id in g.sim.nodes.iter().map(|n| n.id.clone()).collect::<Vec<_>>() { g.drop(&id); } g.sim.load(s); for n in &g.sim.nodes { g.land.hold(n.x, n.y, n.foot(), true); } }
        for n in &mut g.sim.nodes { n.bloom = 1.0; n.warm = 1.0; } for e in &mut g.sim.edges { e.drawn = 1.0; } self.quiet = false; g.events.clear(); self.enter(g, i);
        if !self.step().has("cam") { if let Some(s) = (0..i).rev().map(|k| step(ch, k)).find(|s| s.has("cam")) { self.look(g, s.get("cam")); } }
        for n in &mut g.sim.nodes { if n.kind == Kind::K8s && n.cfg.get("hpa") == "on" { n.pods = Some((n.cfg.num("nodes") * 8.0).min(26.0)); } }
    }
    pub fn enter(&mut self, g: &mut Game, i: usize) {
        self.i = i; self.t = 0.0; self.held = 0.0; self.answered = false; self.solved = false; self.leave = None; let s = self.step(); if s.null() { g.events.push(Event::End(self.ch)); return; }
        self.effects(g, s); if let Some(l) = s.get("look").opt() { self.visited.remove(l); } let p = s.get("pick"); if !p.null() { self.was = g.sim.get(p.at(0).str()).map(|n| n.cfg.get(p.at(1).str()).to_string()).unwrap_or_default(); } g.events.push(Event::Step);
    }
    pub fn next(&mut self, g: &mut Game) { self.enter(g, self.i + 1); }
    pub fn over(&self) -> bool { self.step().null() }
    fn can(g: &mut Game, s: &Json) { for (k, v) in s.get("can").obj() { let v = v.yes(); match k.as_str() { "wire" => g.can.wire = v, "cut" => g.can.cut = v, "look" => g.can.look = v, "load" => g.can.load = v, _ => {} } } }
    fn look(&self, g: &mut Game, c: &Json) { let e = match c.opt() { Some(id) => g.sim.get(id).map(|n| Event::Look(n.x, n.y, 1.15)), None => { let (x, y) = place(c.at(0).num(), c.at(1).num()); Some(Event::Look(x, y, c.at(2).num())) } }; if let Some(e) = e { g.events.push(e); } }
    /// what a step changes
    pub fn effects(&mut self, g: &mut Game, s: &Json) {
        for p in many(s.get("add")) { if g.sim.get(p.at(1).str()).is_none() { self.build(g, p); } } for (a, b) in pairs(s.get("link")) { g.link(a, b); } for (a, b) in pairs(s.get("cut")) { g.sim.unlink(a, b); g.events.push(Event::Linked); } for id in list(s.get("drop")) { g.drop(id); }
        for id in list(s.get("down")) { if let Some(n) = g.sim.get_mut(id) { n.up = false; } g.sim.touch(); } let q = self.quiet; for id in list(s.get("up")) { if let Some(n) = g.sim.get_mut(id) { n.up = true; n.bloom = if q { 1.0 } else { 0.2 }; n.warm = 0.0; n.q = 0.0; } g.sim.touch(); }
        for p in many(s.get("set")) { if let Some(n) = g.sim.get_mut(p.at(0).str()) { n.cfg.set(p.at(1).str(), &p.at(2).text()); } g.sim.touch(); }
        if s.has("rps") { g.sim.rps = s.get("rps").num(); } if s.has("mix") { g.sim.set_mix(s.get("mix")); } if s.has("spike") { g.sim.spike = s.get("spike").num(); } if s.has("flood") { g.sim.flood = s.get("flood").num(); }
        if s.has("region") { let was = g.sim.region_down; let now = s.get("region").num() as i32; g.sim.region_down = now; if now < 0 { for n in &mut g.sim.nodes { if n.region == was { n.up = true; n.bloom = 0.3; n.q = 0.0; } } g.sim.touch(); } }
        if s.has("rules") { g.sim.set_rules(s.get("rules")); } for p in many(s.get("weight")) { if let Some(n) = g.sim.get_mut(p.at(0).str()) { n.weight = p.at(1).num(); } }
        if let Some(id) = s.get("cold").opt() { if let Some(n) = g.sim.get_mut(id) { n.warm = 0.0; } } let w = s.get("weak"); if !w.null() { if let Some(n) = g.sim.get_mut(w.at(0).str()) { n.weak = w.at(1).num(); } }
        if s.has("talk") { g.talks = s.get("talk").arr().iter().map(|t| { let o = t.at(2); Talk { a: t.at(0).str().into(), b: t.at(1).str().into(), every: o.get("every").num_or(1.1), loss: o.get("loss").num(), shape: o.get("shape").num_or(1.0) as u8, due: 0.2, flip: false } }).collect(); }
        for d in list(s.get("dial")) { if !self.dials.iter().any(|x| x == d) { self.dials.push(d.into()); } } for d in list(s.get("undial")) { self.dials.retain(|x| x != d); } for o in list(s.get("open")) { self.open.insert(o.into()); } Self::can(g, s); if s.has("give") { self.gives = list(s.get("give")).into_iter().map(String::from).collect(); }
        for p in many(s.get("paint")) { let (x, y) = place(p.at(0).num(), p.at(1).num()); g.land.paint(x, y, p.at(2).num(), self.quiet); } if s.has("cam") && !self.quiet { self.look(g, s.get("cam")); }
    }
    /// choose an option. Web servers behind one balancer run one program, so what belongs to the program changes on all of them
    pub fn set(&self, g: &mut Game, id: &str, k: &str, v: &str) {
        let Some(n) = g.sim.get(id) else { return }; let (region, web) = (n.region, n.kind == Kind::Server && n.cfg.get("role") == "web" && ["api", "model", "retry", "disk"].contains(&k));
        for m in &mut g.sim.nodes { if m.id == id || (web && m.kind == Kind::Server && m.cfg.get("role") == "web" && m.region == region) { m.cfg.set(k, v); } } g.sim.touch();
    }
    fn build(&self, g: &mut Game, p: &Json) -> String { let k = Kind::parse(p.at(0).str()).expect("a known kind"); let (x, y) = place(p.at(2).num(), p.at(3).num()); g.put(k, x, y, p.at(4), Some(p.at(1).str())) }
    // ---- the thing to do now
    pub fn todo(&self, g: &Game) -> Vec<&'static Json> { many(self.step().get("put")).iter().filter(|p| g.sim.get(p.at(1).str()).is_none()).collect() }
    pub fn gaps(&self, g: &Game) -> Vec<(&'static str, &'static str)> { let s = self.step(); if !s.has("wire") || !self.todo(g).is_empty() { return vec![]; } pairs(s.get("wire")).into_iter().filter(|(a, b)| g.sim.get(a).is_some() && g.sim.get(b).is_some() && !g.sim.linked(a, b)).collect() }
    pub fn hint(&self, g: &Game, kind: Kind) -> Option<(f64, f64)> { let p = self.todo(g).into_iter().find(|q| q.at(0).str() == kind.id())?; let (x, y) = place(p.at(2).num(), p.at(3).num()); Some(spot(&*g.land, x, y, def(kind).foot)) }
    pub fn name_for(&self, g: &Game, kind: Kind) -> Option<&'static str> { self.todo(g).into_iter().find(|q| q.at(0).str() == kind.id()).map(|p| p.at(1).str()) }
    pub fn placed(&self, g: &mut Game, id: &str) { let s = self.step(); if let Some(p) = many(s.get("put")).iter().find(|q| q.at(1).str() == id) { if let Some(n) = g.sim.get_mut(id) { n.cfg.merge(p.at(4)); } g.sim.touch(); } for (a, b) in pairs(s.get("auto")) { if (a == id || b == id) && g.sim.get(a).is_some() && g.sim.get(b).is_some() { g.link(a, b); } } }
    /// machines the step is about, to ring with ink
    pub fn wanted(&self, g: &Game) -> Vec<String> { let s = self.step(); if let Some((a, b)) = self.gaps(g).first() { return vec![a.to_string(), b.to_string()]; } if s.has("pick") { return vec![s.get("pick").at(0).str().into()]; } if let Some(l) = s.get("look").opt() { if !self.visited.contains(l) { return self.node(g, l).map(|n| n.id.clone()).into_iter().collect(); } } vec![] }
    /// the machine a look path starts from: by its name first, else by its kind
    pub fn node<'a>(&self, g: &'a Game, path: &str) -> Option<&'a Node> { let k = path.split('/').next()?; g.sim.get(k).or_else(|| g.sim.nodes.iter().find(|n| n.kind.id() == k)) }
    /// what the shelf offers now
    pub fn kinds(&self, g: &Game) -> Vec<Kind> { let mut v: Vec<Kind> = vec![]; let t = self.todo(g); let names: Vec<&str> = if t.is_empty() { self.gives.iter().map(|s| s.as_str()).collect() } else { t.iter().map(|p| p.at(0).str()).collect() }; for n in names { if let Some(k) = Kind::parse(n) { if !v.contains(&k) { v.push(k); } } } v }
    pub fn read(sim: &Sim, k: &str) -> f64 { match k { "p50" => sim.m.p50, "p95" => sim.m.p95, "p99" => sim.m.p99, "err" => sim.m.err, "cost" => sim.m.cost, "hit" => sim.m.hit, "rps" => sim.m.rps, "backlog" => sim.backlog, _ => sim.busiest() } }
    pub fn met(&self, g: &Game, goal: &str) -> bool { g.sim.enough() && goal.split_whitespace().all(|c| { let Some(i) = c.find(['<', '>']) else { return false }; let (v, w) = (Self::read(&g.sim, &c[..i]), c[i + 1..].parse::<f64>().unwrap_or(0.0)); if &c[i..=i] == "<" { v < w } else { v > w } }) }
    /// what the story needs later stays: the player may take away only what they added themselves
    pub fn own(&self, id: &str) -> bool { self.free() || !self.fixed.contains(id) }
    pub fn own_link(&self, a: &str, b: &str) -> bool { self.free() || !self.fixed.contains(&format!("{a}-{b}")) }
    pub fn is_open(&self, kind: Kind, key: &str) -> bool { self.open.contains(kind.id()) || self.open.contains(&format!("{}.{}", kind.id(), key)) }
    fn needs(&self, g: &Game, s: &Json) -> bool { s.get("need").arr().iter().all(|q| g.sim.nodes.iter().any(|n| n.kind.id() == q.at(0).str() && n.cfg.get(q.at(1).str()) == q.at(2).text())) }
    pub fn done(&self, g: &Game) -> bool {
        let s = self.step(); if !self.todo(g).is_empty() || !self.gaps(g).is_empty() { return false; }
        let p = s.get("pick"); if !p.null() { let v = g.sim.get(p.at(0).str()).map(|n| n.cfg.get(p.at(1).str()).to_string()).unwrap_or_default(); if if p.at(2).str() == "*" { v == self.was } else { !p.at(2).str().split('|').any(|o| o == v) } { return false; } }
        if let Some(l) = s.get("look").opt() { if !self.visited.contains(l) { return false; } } if s.has("code") && !self.solved || s.has("ask") && !self.answered { return false; } if s.has("goal") && self.held < s.get("hold").num_or(3.0) { return false; } !(s.has("wait") && self.t < s.get("wait").num())
    }
    /// steps with nothing to do wait for the player to read on
    pub fn reads(&self) -> bool { let s = self.step(); !s.null() && !["put", "wire", "pick", "look", "code", "goal", "wait", "ask"].iter().any(|k| s.has(k)) }
    pub fn tick(&mut self, g: &mut Game, dt: f64) {
        let s = self.step(); if s.null() || !self.live { return; } self.t += dt; if s.has("goal") { self.held = if self.met(g, s.get("goal").str()) && self.needs(g, s) { self.held + dt } else { (self.held - dt * 2.0).max(0.0) }; }
        if let Some(l) = self.leave { if l <= dt { self.leave = None; self.next(g); } else { self.leave = Some(l - dt); } } else if !self.hold && !self.reads() && !s.has("ask") && self.done(g) { self.leave = Some(if s.has("goal") || s.has("wait") { 0.2 } else { 0.65 }); }
    }
    pub fn holds(&self, g: &Game, secs: &mut f64, dt: f64) { let s = self.step(); *secs = if self.met(g, s.get("goal").str()) && self.needs(g, s) { *secs + dt } else { (*secs - 1.0).max(0.0) }; }
    /// do a step for the player: for the hint button, for jumping ahead, and for the tests
    pub fn solve(&mut self, g: &mut Game, s: &Json, quick: bool) {
        for p in many(s.get("put")) { if g.sim.get(p.at(1).str()).is_none() { let id = self.build(g, p); if !quick { g.events.push(Event::Put(id)); } } } for (a, b) in pairs(s.get("auto")).into_iter().chain(pairs(s.get("wire"))) { g.link(a, b); }
        let p = s.get("pick"); if !p.null() { if let Some(n) = g.sim.get(p.at(0).str()) { let (id, k) = (n.id.clone(), p.at(1).str()); let v = if p.at(2).str() == "*" { def(n.kind).groups.iter().find(|q| q.key == k).and_then(|q| q.opts.iter().find(|o| o.id != n.cfg.get(k))).map(|o| o.id.clone()) } else { p.at(2).str().split('|').next().map(String::from) }; if let Some(v) = v { self.set(g, &id, k, &v); } } }
        if let Some(l) = s.get("look").opt() { self.visited.insert(l.into()); } if s.has("code") { self.solved = true; } if s.has("ask") { self.answered = true; } for f in s.get("fix").arr() { self.effects(g, f); self.solve(g, f, quick); }
    }
}
