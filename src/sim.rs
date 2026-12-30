//! The traffic. Two views of one model: expected rates flow through the machines every tick and fill them; then single
//! requests walk through with random waits, which gives honest percentiles and the drops of ink on screen.
use crate::algos::{self, Srv};
use crate::json::Json;
use crate::kinds::{self, api, def, Cfg, Class, Kind, APPS};
use crate::util::{clamp, hash, Rng};
use std::collections::{HashMap, HashSet, VecDeque};
use std::rc::Rc;

#[derive(Clone, Debug)]
pub struct Node {
    pub id: String, pub kind: Kind, pub x: f64, pub y: f64, pub cfg: Cfg, pub up: bool, pub load: f64, pub q: f64, pub drop: f64, pub dem: f64, pub bloom: f64, pub seed: f64, pub region: i32, pub warm: f64,
    pub weight: f64, pub weak: f64, pub slow: f64, pub pods: Option<f64>, pub stock: f64, pub want: f64, pub jobs: f64, sig: String, shares: Vec<f64>, pub fell: f64,
}
impl Node { fn service(&self) -> bool { self.cfg.get("role") == "service" } pub fn foot(&self) -> (i32, i32) { def(self.kind).foot } pub fn client(&self) -> bool { def(self.kind).client } }
#[derive(Clone, Debug)]
pub struct Edge { pub a: String, pub b: String, pub style: u8, pub drawn: f64, pub load: f64, pub f: f64 }
/// somewhere a request can go next: which machine, along which way, over how many seas
#[derive(Debug)]
pub struct Target { pub to: usize, pub path: Vec<usize>, pub sea: i32 }
type Ways = Vec<(Rc<Target>, f64)>;
struct Step { ts: Ways, cls: Class, p: f64, aside: bool }
struct Plan { cpu: f64, base: f64, steps: Vec<Step> }
#[derive(Clone, Debug)]
pub struct Walk { pub ok: bool, pub ms: f64, pub why: String, pub spans: Vec<(usize, f64)>, pub path: Vec<usize>, pub cls: Class }
#[derive(Clone, Default, Debug)]
pub struct Rules { pub dns: bool, pub trips: bool, pub rtt: f64, pub rows: Option<f64>, pub ws: bool }
#[derive(Clone, Default, Debug)]
pub struct Measure { pub rps: f64, pub want: f64, pub p50: f64, pub p95: f64, pub p99: f64, pub err: f64, pub cost: f64, pub hit: f64, pub why: String }
#[derive(Clone, Copy, PartialEq, Eq, Hash)]
enum Only { Any, Web, Service }
struct Lat { t: f64, ms: f64, ok: bool, why: String }

pub struct Sim {
    pub nodes: Vec<Node>, pub edges: Vec<Edge>, pub v: u64, pub next: u32, pub t: f64, pub rps: f64, pub mix: Vec<(Class, f64)>, pub rules: Rules, pub spike: f64, pub flood: f64, pub region_down: i32, lat: Vec<Lat>, pub hist: Vec<(f64, f64, f64)>,
    pub m: Measure, rnd: Rng, pub backlog: f64, sample_t: f64, nv: u64, nb: Vec<Vec<usize>>, cache: HashMap<(usize, u32, Only), Rc<Vec<Rc<Target>>>>, wire: HashMap<(usize, usize), usize>, at: HashMap<String, usize>,
    /// hit rate of the player's own cache, and shares of the player's own balancer, once their code has run
    pub mine_lru: Option<f64>, pub mine_lb: bool, pub mine_shares: HashMap<String, Option<Vec<f64>>>, pub mine_ask: Vec<(String, Vec<Srv>)>,
}
const DOORS: [Kind; 6] = [Kind::Gateway, Kind::Lb, Kind::Dc, Kind::K8s, Kind::Docker, Kind::Server];

/// the three towns the story reaches: home, and two far coasts
pub fn region(x: f64, y: f64) -> i32 { if (x - 48.0).hypot(y + 48.0) < 20.0 { 1 } else if (x + 48.0).hypot(y - 48.0) < 20.0 { 2 } else { 0 } }

impl Default for Sim { fn default() -> Self { Self::new() } }
impl Sim {
    pub fn new() -> Self { Sim { nodes: vec![], edges: vec![], v: 1, next: 1, t: 0.0, rps: 0.0, mix: vec![(Class::Read, 1.0)], rules: Rules::default(), spike: 1.0, flood: 0.0, region_down: -1, lat: vec![], hist: vec![], m: Measure::default(), rnd: Rng::new(77), backlog: 0.0, sample_t: 0.0, nv: 0, nb: vec![], cache: HashMap::new(), wire: HashMap::new(), at: HashMap::new(), mine_lru: None, mine_lb: false, mine_shares: HashMap::new(), mine_ask: vec![] } }
    pub fn add(&mut self, kind: Kind, x: f64, y: f64, cfg: &Json, id: Option<&str>) -> usize {
        let id = match id { Some(i) => i.to_string(), None => { let s = format!("{}{}", kind.id(), self.next); self.next += 1; s } }; let mut c = def(kind).cfg.clone(); c.merge(cfg);
        let seed = (hash(&id) % 1000) as f64 / 1000.0;
        self.nodes.push(Node { id: id.clone(), kind, x, y, cfg: c, up: true, load: 0.0, q: 0.0, drop: 0.0, dem: 0.0, bloom: 0.0, seed, region: region(x, y), warm: 0.0, weight: 1.0, weak: 1.0, slow: 1.0, pods: None, stock: 0.0, want: 0.0, jobs: 0.0, sig: String::new(), shares: vec![], fell: 0.0 }); self.at.insert(id, self.nodes.len() - 1); self.v += 1; self.nodes.len() - 1
    }
    pub fn remove(&mut self, id: &str) { self.nodes.retain(|n| n.id != id); self.edges.retain(|e| e.a != id && e.b != id); self.at = self.nodes.iter().enumerate().map(|(i, n)| (n.id.clone(), i)).collect(); self.v += 1; }
    pub fn clear(&mut self) { self.nodes.clear(); self.edges.clear(); self.at.clear(); self.v += 1; }
    /// forget the last run, before a chapter begins
    pub fn reset(&mut self) { self.rps = 0.0; self.mix = vec![(Class::Read, 1.0)]; self.rules = Rules::default(); self.spike = 1.0; self.flood = 0.0; self.region_down = -1; self.lat.clear(); self.hist.clear(); self.next = 1; }
    pub fn idx(&self, id: &str) -> Option<usize> { self.at.get(id).copied() }
    pub fn get(&self, id: &str) -> Option<&Node> { self.idx(id).map(|i| &self.nodes[i]) }
    pub fn get_mut(&mut self, id: &str) -> Option<&mut Node> { let i = self.idx(id)?; Some(&mut self.nodes[i]) }
    pub fn touch(&mut self) { self.v += 1; }
    pub fn linked(&self, a: &str, b: &str) -> bool { self.edges.iter().any(|e| (e.a == a && e.b == b) || (e.a == b && e.b == a)) }
    pub fn link(&mut self, a: &str, b: &str, style: Option<u8>) -> bool {
        if a == b || self.linked(a, b) { return false; } let (Some(p), Some(q)) = (self.get(a), self.get(b)) else { return false }; let any = |k: Kind| p.kind == k || q.kind == k;
        let style = style.unwrap_or(if p.kind == Kind::Landing && q.kind == Kind::Landing { 2 } else if any(Kind::Mobile) { 3 } else if any(Kind::Server) || p.client() || q.client() { 0 } else { 1 });
        self.edges.push(Edge { a: a.into(), b: b.into(), style, drawn: 0.0, load: 0.0, f: 0.0 }); self.v += 1; true
    }
    pub fn unlink(&mut self, a: &str, b: &str) { self.edges.retain(|e| !((e.a == a && e.b == b) || (e.a == b && e.b == a))); self.v += 1; }
    pub fn all(&self, k: Kind) -> impl Iterator<Item = &Node> { self.nodes.iter().filter(move |n| n.kind == k) }
    pub fn cap(&self, i: usize) -> f64 { let n = &self.nodes[i]; kinds::cap(n.kind, &n.cfg, n.pods.unwrap_or(4.0)) }
    pub fn enough(&self) -> bool { self.lat.len() > 30 }

    fn fresh(&mut self) {
        if self.nv == self.v { return; }
        self.nb = vec![vec![]; self.nodes.len()]; self.wire.clear(); self.cache.clear();
        for (k, e) in self.edges.iter().enumerate() { if let (Some(&a), Some(&b)) = (self.at.get(&e.a), self.at.get(&e.b)) { self.nb[a].push(b); self.nb[b].push(a); self.wire.insert((a, b), k); self.wire.insert((b, a), k); } }
        self.nv = self.v;
    }
    pub fn neighbours(&mut self) -> &Vec<Vec<usize>> { self.fresh(); &self.nb }
    /// every machine of these kinds that n can reach through switches, routers and sea cables, nearest first
    fn reach(&mut self, n: usize, mask: u32, only: Only) -> Rc<Vec<Rc<Target>>> {
        self.fresh(); let key = (n, mask, only); if let Some(r) = self.cache.get(&key) { return r.clone(); }
        let mut r: Vec<Rc<Target>> = vec![]; let mut seen = HashSet::from([n]); let mut q = VecDeque::from([(n, vec![n], 0)]);
        while let Some((c, path, sea)) = q.pop_front() { for &id in &self.nb[c] { if !seen.insert(id) { continue; } let (m, here) = (&self.nodes[id], &self.nodes[c]); let mut p = path.clone(); p.push(id); let sea = sea + (here.kind == Kind::Landing && m.kind == Kind::Landing) as i32; let ok = match only { Only::Any => true, Only::Web => !m.service(), Only::Service => m.service() }; if mask & m.kind.bit() != 0 && ok { r.push(Rc::new(Target { to: id, path: p, sea })); } else if def(m.kind).pass && m.up { q.push_back((id, p, sea)); } } }
        r.sort_by(|a, b| a.sea.cmp(&b.sea).then(a.path.len().cmp(&b.path.len()))); let r = Rc::new(r); self.cache.insert(key, r.clone()); r
    }
    fn near(&mut self, n: usize, mask: u32, only: Only) -> Vec<Rc<Target>> { let r = self.reach(n, mask, only); let mut v: Vec<_> = r.iter().filter(|t| self.nodes[t.to].up).cloned().collect(); if v.is_empty() { v = r.to_vec(); } if let Some(s) = v.first().map(|t| t.sea) { v.retain(|t| t.sea == s); } v }
    /// as near, but nothing at all when every one of them is down: for helpers one can do without
    fn live(&mut self, n: usize, mask: u32) -> Vec<Rc<Target>> { let mut v = self.near(n, mask, Only::Any); v.retain(|t| self.nodes[t.to].up); v }
    fn even(ts: Vec<Rc<Target>>) -> Ways { let w = 1.0 / ts.len() as f64; ts.into_iter().map(|t| (t, w)).collect() }
    fn dns_mode(&self, m: &str) -> bool { self.nodes.iter().any(|d| d.kind == Kind::Dns && d.cfg.get("mode") == m) }
    /// where a client's request comes in
    fn entry(&mut self, n: usize, cls: Class) -> Ways {
        if cls == Class::Static { let c = self.live(n, Kind::Cdn.bit()); if let Some(t) = c.into_iter().next() { return vec![(t, 1.0)]; } }
        let geo = self.dns_mode("geo"); let mut sea = 99;
        if geo { let all = self.reach(n, DOORS.iter().map(|k| k.bit()).sum(), Only::Web); for t in all.iter() { if t.sea < sea && self.alive(t.to) { sea = t.sea; } } }
        for k in DOORS {
            let mut ts = self.reach(n, k.bit(), if k == Kind::Server { Only::Web } else { Only::Any }).to_vec(); if geo && sea < 9 { ts = ts.into_iter().filter(|t| t.sea == sea && self.alive(t.to)).collect(); } if ts.is_empty() { continue; } if geo { return Self::even(ts); }
            if k != Kind::Server && self.dns_mode("simple") { ts.sort_by(|a, b| self.nodes[a.to].id.cmp(&self.nodes[b.to].id)); ts.truncate(1); } return Self::even(ts);
        }
        vec![]
    }
    fn alive(&mut self, i: usize) -> bool { let n = &self.nodes[i]; if !n.up { return false; } if n.kind != Kind::Lb && n.kind != Kind::Gateway { return true; } self.backends(i).iter().any(|t| self.nodes[t.to].up) }
    fn backends(&mut self, n: usize) -> Vec<Rc<Target>> {
        if self.nodes[n].kind == Kind::Gateway { let l = self.reach(n, Kind::Lb.bit(), Only::Any); if let Some(f) = l.first() { return l.iter().filter(|t| t.sea == f.sea).cloned().collect(); } }
        let r = self.reach(n, APPS, Only::Web); match r.first() { Some(f) => r.iter().filter(|t| t.sea == f.sea).cloned().collect(), None => vec![] }
    }
    /// the balancer's split, from running its real algorithm on these very servers
    fn split(&mut self, n: usize) -> Ways {
        let mut ts = self.backends(n); if self.nodes[n].kind == Kind::Gateway { return Self::even(ts); }
        if self.nodes[n].cfg.get("health") == "on" { let up: Vec<_> = ts.iter().filter(|t| self.nodes[t.to].up).cloned().collect(); if !up.is_empty() { ts = up; } } if ts.is_empty() { return vec![]; }
        let algo = self.nodes[n].cfg.get("algo").to_string(); let mut sig = format!("{}{}", self.v, algo); for t in &ts { sig += &format!("{}{},", self.nodes[t.to].id, self.cap(t.to).round()); }
        if self.nodes[n].sig != sig {
            let s: Vec<Srv> = ts.iter().map(|t| Srv::new(&self.nodes[t.to].id, self.cap(t.to) / 240.0)).collect();
            let sh = if algo == "mine" { let key = s.iter().map(|q| format!("{}:{}", q.id, (q.w * 10.0).round())).collect::<Vec<_>>().join(","); match self.mine_shares.get(&key) { Some(Some(v)) => v.clone(), Some(None) => algos::shares("rr", &s), None => { if self.mine_lb { self.mine_shares.insert(key.clone(), None); self.mine_ask.push((key, s.clone())); } algos::shares("rr", &s) } } } else { algos::shares(&algo, &s) };
            self.nodes[n].sig = sig; self.nodes[n].shares = sh;
        }
        let w = 1.0 / ts.len() as f64; let sh = &self.nodes[n].shares; ts.into_iter().enumerate().map(|(i, t)| (t, sh.get(i).copied().unwrap_or(w))).collect()
    }
    pub fn resplit(&mut self) { for n in self.nodes.iter_mut().filter(|n| n.kind == Kind::Lb) { n.sig.clear(); } }
    pub fn shares_of(&self, id: &str) -> Vec<f64> { self.get(id).map(|n| n.shares.clone()).unwrap_or_default() }
    fn to(&mut self, s: &mut Vec<Step>, n: usize, mask: u32, cls: Class, p: f64, only: Only) -> bool { let t = self.near(n, mask, only); if t.is_empty() { return false; } s.push(Step { ts: Self::even(t), cls, p, aside: false }); true }
    /// what a machine does with a request: its own work, then steps to others
    fn plan(&mut self, n: usize, cls: Class) -> Plan {
        use Kind::*; let mut s: Vec<Step> = vec![]; let kind = self.nodes[n].kind; let c = self.nodes[n].cfg.clone(); let done = |cpu, base, steps| Plan { cpu, base, steps }; let st = |ts, cls, p| Step { ts, cls, p, aside: false };
        match kind {
            Lb => { let ts = self.split(n); s.push(st(ts, cls, 1.0)); return done(1.0, if c.get("layer") == "l4" { 0.1 } else { 0.4 }, s); }
            Gateway => {
                if cls == Class::Flood { let keep = match c.get("limit") { "fixed" => 0.25, "sliding" => 0.06, "bucket" => 0.04, _ => 1.0 }; let b = self.backends(n); s.push(st(Self::even(b), cls, keep)); return done(if keep < 1.0 { 0.35 } else { 1.0 }, 0.3, s); }
                if c.get("auth") == "session" && !self.to(&mut s, n, Cache.bit(), Class::Get, 1.0, Only::Any) { self.to(&mut s, n, Db.bit(), Class::Read, 1.0, Only::Any); }
                let b = self.backends(n); s.push(st(Self::even(b), cls, 1.0)); return done(1.0, if c.get("auth") == "jwt" { 0.6 } else { 0.4 }, s);
            }
            Cdn => { let hit = if c.get("mode") == "push" { 0.98 } else { 0.95 } * self.nodes[n].warm; if !self.to(&mut s, n, Object.bit(), Class::Static, 1.0 - hit, Only::Any) { let e = self.reach(n, DOORS.iter().map(|k| k.bit()).sum(), Only::Web); if let Some(t) = e.first() { s.push(st(vec![(t.clone(), 1.0)], Class::Static, 1.0 - hit)); } } return done(1.0, 3.0, s); }
            Cache => return done(1.0, 0.5, s),
            Db => {
                let rows = 1.0 + self.rules.rows.unwrap_or(1.0); let slow = match c.get("index") { "hash" => 0.45, "btree" => 0.4, _ => 9.0 * rows }; let lsm = c.get("engine") == "lsm"; let iso = match c.get("iso") { "ru" => 0.9, "si" => 1.1, "ser" => 1.7, _ => 1.0 }; let on = c.get("pool") == "on"; let pool = if on { 0.0 } else { 0.25 };
                let mut base = if c.get("index") == "none" { 45.0 } else { 2.5 } + if on { 0.0 } else { 7.0 };
                let cpu = if cls == Class::Write || cls == Class::Upload { let r = self.live(n, Replica.bit()); if !r.is_empty() { let aside = self.nodes[r[0].to].cfg.get("mode") == "async"; s.push(Step { ts: Self::even(r), cls: Class::Copy, p: 1.0, aside }); } (if lsm { 0.35 } else { 0.9 }) * iso + pool } else { (if cls == Class::Search { 26.0 } else { slow * if lsm { 1.35 } else { 1.0 } }) + pool };
                if cls == Class::Search { base += 120.0; } return done(cpu, base, s);
            }
            Replica => return done(match cls { Class::Copy => 0.25, Class::Search => 26.0, _ => 0.4 }, 2.5, s),
            Nosql => { let q = c.get("q"); return done(match (cls == Class::Write, q) { (true, "one") => 0.3, (true, "quorum") => 0.7, (true, _) => 1.0, (false, "one") => 0.3, (false, "quorum") => 0.6, _ => 0.9 }, match q { "one" => 1.5, "quorum" => 3.5, _ => 9.0 }, s); }
            Object => return done(1.0, 12.0, s), Queue => return done(1.0, 1.2, s), Search => return done(1.0, 6.0, s),
            Gpu => return done(1.0, match c.get("batch") { "one" => 45.0, "static" => 90.0, _ => 60.0 }, s),
            Dc => return done(cls.cpu() * 0.8, 9.0, s), Worker | Vault | Lake | Monitor => return done(1.0, 1.0, s), _ => {}
        }
        // application code: server, docker, kubernetes
        let a = api(c.get("api")).0; let disk = match c.get("disk") { "hdd" => 8.0, "nvme" => 0.08, _ => 0.3 }; let mut cpu = cls.cpu() * a; let mut base = 1.5 + 2.0 * a; if kind == Docker || kind == K8s { base += 0.2; }
        if c.get("role") == "service" { return done(1.2, 8.0 * self.nodes[n].slow, s); }
        match cls {
            Class::Static => if !self.to(&mut s, n, Object.bit(), Class::Static, 1.0, Only::Any) { base += disk * 1.5; cpu += 0.5; },
            Class::Read => { let ca = self.live(n, Cache.bit()); let mut miss = 1.0; if !ca.is_empty() { miss = 1.0 - self.hit(ca[0].to); s.push(st(Self::even(ca), Class::Get, 1.0)); } if !self.rows(&mut s, n, Class::Read, miss) { cpu += 0.6; base += disk * 1.5; } }
            Class::Write => {
                let ca = self.live(n, Cache.bit()); let w = ca.first().map(|t| self.nodes[t.to].cfg.get("write").to_string()).unwrap_or_default(); self.to(&mut s, n, Server.bit(), Class::Rpc, 1.0, Only::Service); if w == "through" { s.push(st(Self::even(ca.clone()), Class::Get, 1.0)); }
                if w == "back" { s.push(st(Self::even(ca), Class::Get, 1.0)); self.rows(&mut s, n, Class::Write, 0.25); s.last_mut().unwrap().aside = true; } else if !self.rows(&mut s, n, Class::Write, 1.0) { cpu += 1.0; base += disk * 2.0; }
            }
            Class::Search => if !(self.to(&mut s, n, Search.bit(), cls, 1.0, Only::Any) || self.to(&mut s, n, Replica.bit(), cls, 1.0, Only::Any) || self.to(&mut s, n, Db.bit(), cls, 1.0, Only::Any)) { cpu += 8.0; },
            Class::Job => if !self.to(&mut s, n, Queue.bit(), cls, 1.0, Only::Any) { cpu += 7.0; base += 380.0; },
            Class::Upload => if !self.to(&mut s, n, Object.bit(), cls, 1.0, Only::Any) { cpu += 2.0; base += disk * 9.0; self.to(&mut s, n, Db.bit(), cls, 1.0, Only::Any); },
            Class::Infer => if !self.to(&mut s, n, Gpu.bit(), cls, 1.0, Only::Any) { cpu += 55.0; base += 1800.0; },
            Class::Live => if c.get("live") != "ws" && !self.rules.ws { cpu *= 5.0; base += 900.0; },
            Class::Flood => { self.rows(&mut s, n, Class::Read, 0.6); } _ => {}
        }
        done(cpu, base, s)
    }
    /// to wherever the rows live: the many equal nodes, the copies, or the one database
    fn rows(&mut self, s: &mut Vec<Step>, n: usize, k: Class, mut p: f64) -> bool {
        let nos = self.near(n, Kind::Nosql.bit(), Only::Any); if !nos.is_empty() { let own = if self.near(n, Kind::Db.bit(), Only::Any).is_empty() { 0.0 } else { 0.15 }; s.push(Step { ts: Self::even(nos), cls: k, p: p * (1.0 - own), aside: false }); if own == 0.0 { return true; } p *= own; }
        if k == Class::Write { return self.to(s, n, Kind::Db.bit(), k, p, Only::Any); }
        let r = self.live(n, Kind::Replica.bit()); if r.is_empty() { return self.to(s, n, Kind::Db.bit(), k, p, Only::Any); } let d = self.live(n, Kind::Db.bit()); let ts = if d.is_empty() || r[0].sea < d[0].sea { r } else { r.into_iter().chain(d).collect() }; s.push(Step { ts: Self::even(ts), cls: k, p, aside: false }); true
    }
    /// the policy's measured rate on a small, hard trace; more memory gives each key more chances to stay
    pub fn hit(&self, i: usize) -> f64 { let k = &self.nodes[i]; let pol = k.cfg.get("policy"); let r = match self.mine_lru { Some(v) if pol == "lru" && v > 0.0 => v, _ => algos::hit_rate(pol, 200) }; k.warm * (1.0 - (1.0 - r).powf(match k.cfg.get("size") { "S" => 2.5, "M" => 5.0, _ => 8.0 })).min(0.98) }
    pub fn clients(&self) -> Vec<usize> { (0..self.nodes.len()).filter(|i| self.nodes[*i].client()).collect() }

    fn hop(&mut self, p: &[usize], r: f64) { for i in 1..p.len() { if let Some(&e) = self.wire.get(&(p[i - 1], p[i])) { self.edges[e].f += r; } if i < p.len() - 1 { self.nodes[p[i]].want += r; } } }
    fn flow(&mut self, i: usize, cls: Class, r: f64, deep: u32) {
        if r < 1e-3 || deep > 7 { return; } let p = self.plan(i, cls); let n = &mut self.nodes[i]; n.want += r * p.cpu; if n.kind == Kind::Queue { n.jobs += r; } if !n.up { return; }
        let pass = r * (1.0 - n.drop); let again = match n.cfg.get("retry") { "now" => 2.4, "backoff" => 0.35, "breaker" => -0.75, _ => 0.0 };
        for s in &p.steps { for (t, w) in &s.ts { let bad = &self.nodes[t.to]; let storm = 1.0 + if bad.up { bad.drop } else { 0.9 } * again; let q = pass * s.p * w * storm; self.hop(&t.path, q); self.flow(t.to, s.cls, q, deep + 1); } }
    }
    /// one tick
    pub fn step(&mut self, dt: f64) {
        self.t += dt; self.fresh(); let day = 1.0 + 0.12 * (self.t * 0.13).sin() + 0.04 * (self.t * 0.7).sin(); let rate = self.rps * self.spike * day; let cl = self.clients(); let mut w: f64 = cl.iter().map(|c| self.nodes[*c].weight).sum(); if w == 0.0 { w = 1.0; }
        let gone = self.region_down; let mut dark = false;
        for n in &mut self.nodes { n.want = 0.0; n.jobs = 0.0; if n.bloom < 1.0 { n.bloom = (n.bloom + dt * 0.75).min(1.0); } if n.region == gone && n.up && !n.client() && !def(n.kind).pass && n.kind != Kind::Dns && n.kind != Kind::Cdn { n.up = false; dark = true; } n.warm = clamp(n.warm + if n.up { dt / 7.0 } else { -1.0 }, 0.0, 1.0); }
        if dark { self.v += 1; self.fresh(); }
        for e in &mut self.edges { e.f = 0.0; e.drawn = (e.drawn + dt * 1.6).min(1.0); }
        for &c in &cl { for (cls, share) in self.mix.clone() { let r = rate * share * (self.nodes[c].weight / w) * if cls == Class::Read { self.trips(c) } else { 1.0 }; for (t, k) in self.entry(c, cls) { self.hop(&t.path, r * k); self.flow(t.to, cls, r * k, 0); } } }
        if self.flood > 0.0 { let each = self.flood / cl.len() as f64; for &c in &cl { for (t, k) in self.entry(c, Class::Flood) { self.hop(&t.path, each * k); self.flow(t.to, Class::Flood, each * k, 0); } } }
        self.backlog = 0.0;
        for i in 0..self.nodes.len() {
            if self.nodes[i].client() { continue; }
            { let n = &mut self.nodes[i]; if n.kind == Kind::K8s { let max = n.cfg.num("nodes") * 8.0; let want = if n.cfg.get("hpa") == "on" { clamp((n.want / (260.0 * 0.62)).ceil(), 2.0, max) } else { 6.0 }; let p = n.pods.unwrap_or(4.0); n.pods = Some(p + clamp(want - p, -dt * 1.5, dt * 5.0)); } }
            let cap = self.cap(i) * self.nodes[i].weak; let n = &mut self.nodes[i]; let rho = if n.up { n.want / cap } else { 0.0 }; n.dem += (rho - n.dem) * (dt * 5.0).min(1.0); n.load = clamp(n.dem, 0.0, 1.6); n.q = clamp(n.q + (rho - 1.0) * dt * if rho < 1.0 { 4.0 } else { 1.2 }, 0.0, 3.0); n.drop = if n.up { if n.q > 0.4 && rho > 1.0 { clamp(1.0 - 1.0 / rho, 0.0, 0.95) } else { 0.0 } } else { 1.0 };
            if n.kind == Kind::Queue {
                let jobs = n.jobs; let ws: Vec<_> = self.near(i, Kind::Worker.bit() | Kind::Docker.bit() | Kind::K8s.bit(), Only::Any).into_iter().filter(|t| self.nodes[t.to].kind == Kind::Worker).collect(); let can: f64 = ws.iter().map(|t| self.cap(t.to)).sum(); let st = (self.nodes[i].stock + (jobs - can) * dt).clamp(0.0, 4000.0); /* a full queue takes no more, so the pile can always be worked off */ self.nodes[i].stock = st; let go = can.min(jobs + st);
                for t in &ws { let m = &mut self.nodes[t.to]; m.want += go / ws.len() as f64; m.load = clamp(go / can.max(1.0), 0.0, 1.0); self.hop(&t.path, go / ws.len() as f64); } self.nodes[i].load = clamp(st / 4000.0 + jobs / cap, 0.0, 1.0); self.backlog += st;
            }
        }
        for e in &mut self.edges { e.load += (clamp((1.0 + e.f).log10() / 4.5, 0.0, 1.0) - e.load) * (dt * 4.0).min(1.0); } for &c in &cl { self.nodes[c].load = 0.0; }
        self.sample_t += dt; if self.sample_t > 0.2 && self.rps > 0.0 && !cl.is_empty() { self.sample_t = 0.0; for _ in 0..40 { self.sample(); } self.measure(rate); }
    }
    fn trips(&mut self, c: usize) -> f64 {
        let e = self.entry(c, Class::Read); let Some((t, _)) = e.first() else { return 1.0 }; let mut n = t.to;
        for _ in 0..3 { if !matches!(self.nodes[n].kind, Kind::Lb | Kind::Gateway) { break; } match self.backends(n).first() { Some(b) => n = b.to, None => return 1.0 } }
        let a = self.nodes[n].cfg.get("api"); if self.rules.trips && !a.is_empty() { api(a).1 } else { 1.0 }
    }
    pub fn some_class(&mut self) -> Class { let mut x = self.rnd.next() * self.mix.iter().map(|m| m.1).sum::<f64>(); for (k, v) in &self.mix { x -= v; if x <= 0.0 { return *k; } } self.mix[0].0 }
    pub fn some_client(&mut self) -> usize { let cl = self.clients(); let mut x = self.rnd.next() * cl.iter().map(|c| self.nodes[*c].weight).sum::<f64>(); for &c in &cl { x -= self.nodes[c].weight; if x <= 0.0 { return c; } } cl[0] }
    fn choose(&mut self, ts: &Ways) -> Rc<Target> { let mut x = self.rnd.next(); for (t, w) in ts { x -= w; if x <= 0.0 { return t.clone(); } } ts.last().unwrap().0.clone() }
    fn net(&mut self, t: &Target, w: &mut Walk) -> f64 { let d = t.path.len() as f64 * 0.25 + t.sea as f64 * 72.0 * (1.0 + self.rnd.next() * 0.08); w.path.extend_from_slice(&t.path[1..]); d }
    fn back(t: &Target, w: &mut Walk) { w.path.extend(t.path[..t.path.len() - 1].iter().rev()); }
    fn go(&mut self, i: usize, k: Class, deep: u32, w: &mut Walk) -> f64 {
        if deep > 7 { return 0.0; } let kind = self.nodes[i].kind; if !self.nodes[i].up { w.ok = false; w.why = format!("{} is down", def(kind).name); return 30.0; } if self.rnd.next() < self.nodes[i].drop { w.ok = false; w.why = format!("{} is overloaded", def(kind).name); return 40.0; }
        let p = self.plan(i, k); let rho = self.nodes[i].load.min(0.97); let e1 = -(1.0 - self.rnd.next() * 0.999).ln(); let e2 = -(1.0 - self.rnd.next() * 0.999).ln(); let own = p.base * (0.6 + 0.4 * e1) + (p.base * 0.35 + 1.0) * (rho.powi(3) / (1.0 - rho)) * e2 * 0.5 + self.nodes[i].q * 700.0 * self.rnd.next(); let mut ms = own; w.spans.push((i, own));
        for s in &p.steps {
            if !w.ok || self.rnd.next() > s.p || s.ts.is_empty() { continue; } let t = self.choose(&s.ts); if s.aside { continue; } let there = self.net(&t, w) + self.go(t.to, s.cls, deep + 1, w); Self::back(&t, w); ms += there + t.sea as f64 * 72.0;
            if !w.ok { let r = self.nodes[i].cfg.get("retry").to_string(); if !r.is_empty() && r != "none" { let bad = &self.nodes[t.to]; let odds = if bad.up { bad.drop * bad.drop } else { 1.0 }; if r == "breaker" { w.ok = true; ms = own + 2.0; } else if self.rnd.next() > odds { w.ok = true; ms += if r == "backoff" { 60.0 } else { 8.0 }; } } }
        }
        ms
    }
    /// walk one request; gives its time, where the time went, and its path for the eye
    pub fn walk(&mut self, c: usize, cls: Class) -> Walk {
        let mut w = Walk { ok: true, ms: 0.0, why: String::new(), spans: vec![], path: vec![c], cls }; let lost = |mut w: Walk, why: &str| { w.ok = false; w.why = why.into(); w }; let mut ms = 0.0;
        if self.rules.dns { let d = self.near(c, Kind::Dns.bit(), Only::Any); let Some(d) = d.first().cloned() else { return lost(w, "Name not found") }; if self.rnd.next() < 0.08 { ms += self.net(&d, &mut w) + 18.0; Self::back(&d, &mut w); w.spans.push((d.to, 18.0)); } }
        let ts = self.entry(c, cls); if ts.is_empty() { return lost(w, "No way in"); } let t = self.choose(&ts); let trips = if cls == Class::Read && self.rules.trips { self.trips(c) } else { 1.0 }; let near = t.path.len() as f64 * 0.25 + t.sea as f64 * 144.0; w.path.extend_from_slice(&t.path[1..]);
        ms += near * trips + self.go(t.to, cls, 0, &mut w) * (1.0 + (trips - 1.0) * 0.45); Self::back(&t, &mut w); ms += self.rules.rtt * trips; if ms > 6000.0 { w.ok = false; w.why = "Timed out".into(); } w.ms = ms; w
    }
    fn sample(&mut self) { let c = self.some_client(); let k = self.some_class(); let r = self.walk(c, k); self.lat.push(Lat { t: self.t, ms: r.ms, ok: r.ok, why: r.why }); if self.lat.len() > 1200 { self.lat.drain(..300); } }
    fn measure(&mut self, rate: f64) {
        let l: Vec<&Lat> = self.lat.iter().filter(|l| self.t - l.t < 3.0).collect(); let mut g: Vec<f64> = l.iter().filter(|l| l.ok).map(|l| l.ms).collect(); g.sort_by(f64::total_cmp); let at = |q: f64| if g.is_empty() { 0.0 } else { g[((g.len() as f64 * q) as usize).min(g.len() - 1)] };
        let mut why: Vec<(&str, u32)> = vec![]; for q in l.iter().filter(|q| !q.ok) { match why.iter_mut().find(|w| w.0 == q.why) { Some(w) => w.1 += 1, None => why.push((&q.why, 1)) } } let mut top = ("", 0); for w in why { if w.1 > top.1 { top = w; } }
        let err = if l.is_empty() { 0.0 } else { 1.0 - g.len() as f64 / l.len() as f64 }; let hit = self.nodes.iter().position(|n| n.kind == Kind::Cache).map(|i| self.hit(i)).unwrap_or(0.0);
        self.m = Measure { err, p50: at(0.5), p95: at(0.95), p99: at(0.99), rps: rate * (1.0 - err), want: rate, cost: self.price(), hit, why: top.0.to_string() };
        self.hist.push((self.m.p95, err, self.m.rps)); if self.hist.len() > 160 { self.hist.remove(0); }
    }
    pub fn price(&self) -> f64 { self.nodes.iter().map(|n| kinds::cost(n.kind, &n.cfg)).sum() }
    pub fn busiest(&self) -> f64 { self.nodes.iter().filter(|n| !n.client()).map(|n| n.dem).fold(0.0, f64::max) }

    pub fn save(&self) -> Json {
        let mut o = Json::Obj(vec![]); o.set("n", Json::Arr(self.nodes.iter().map(|n| Json::Arr(vec![n.id.as_str().into(), n.kind.id().into(), n.x.into(), n.y.into(), n.cfg.json(), n.weight.into(), n.up.into()])).collect())); o.set("e", Json::Arr(self.edges.iter().map(|e| Json::Arr(vec![e.a.as_str().into(), e.b.as_str().into(), (e.style as f64).into()])).collect()));
        o.set("next", (self.next as f64).into()); o.set("rps", self.rps.into()); o.set("mix", Json::Obj(self.mix.iter().map(|(k, v)| (k.id().to_string(), (*v).into())).collect())); let r = &self.rules; let mut q = Json::Obj(vec![]); q.set("dns", r.dns.into()); q.set("trips", r.trips.into()); q.set("rtt", r.rtt.into()); q.set("ws", r.ws.into()); if let Some(v) = r.rows { q.set("rows", v.into()); } o.set("rules", q); o
    }
    pub fn load(&mut self, s: &Json) {
        self.clear(); self.reset(); for n in s.get("n").arr() { let Some(k) = Kind::parse(n.at(1).str()) else { continue }; let i = self.add(k, n.at(2).num(), n.at(3).num(), n.at(4), Some(n.at(0).str())); let m = &mut self.nodes[i]; m.weight = n.at(5).num_or(1.0); m.up = n.at(6) != &Json::Bool(false); m.bloom = 0.6; m.warm = 1.0; }
        for e in s.get("e").arr() { if self.link(e.at(0).str(), e.at(1).str(), Some(e.at(2).num() as u8)) { self.edges.last_mut().unwrap().drawn = 1.0; } } self.next = s.get("next").num_or(1.0) as u32; self.rps = s.get("rps").num(); self.set_mix(s.get("mix")); self.set_rules(s.get("rules"));
    }
    pub fn set_mix(&mut self, m: &Json) { let v: Vec<_> = m.obj().iter().filter_map(|(k, v)| Some((Class::parse(k)?, v.num()))).collect(); if !v.is_empty() { self.mix = v; } }
    pub fn set_rules(&mut self, m: &Json) { for (k, v) in m.obj() { match k.as_str() { "dns" => self.rules.dns = v.yes(), "trips" => self.rules.trips = v.yes(), "rtt" => self.rules.rtt = v.num(), "ws" => self.rules.ws = v.yes(), "rows" => self.rules.rows = Some(v.num()), _ => {} } } }
}
