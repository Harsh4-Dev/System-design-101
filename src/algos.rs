//! Real, small versions of the algorithms the game compares. What a player sees is measured here, not typed in.
use crate::util::{hash, Rng};
use std::collections::{BTreeMap, HashMap, HashSet, VecDeque};

#[derive(Clone, Debug)]
pub struct Srv { pub id: String, pub w: f64, pub conns: f64, pub ms: f64, pub got: u32 }
impl Srv { pub fn new(id: &str, w: f64) -> Self { Srv { id: id.into(), w, conns: 0.0, ms: 5.0, got: 0 } } }

/// a load balancer's rule, ready to choose
pub struct Lb { algo: String, i: usize, cur: Vec<f64>, ring: Vec<(u32, usize)>, table: Vec<usize> }
impl Lb {
    pub fn new(algo: &str, s: &[Srv]) -> Lb {
        let mut l = Lb { algo: algo.into(), i: 0, cur: vec![0.0; s.len()], ring: vec![], table: vec![] };
        if algo == "ring" { for (k, q) in s.iter().enumerate() { for i in 0..120 { l.ring.push((hash(&format!("{}#{}", q.id, i)), k)); } } l.ring.sort_by_key(|r| r.0); }
        if algo == "maglev" {
            const M: usize = 1009; let mut t = vec![usize::MAX; M]; let mut st: Vec<(usize, usize, usize)> = s.iter().map(|q| (hash(&(q.id.clone() + "o")) as usize % M, hash(&(q.id.clone() + "s")) as usize % (M - 1) + 1, 0)).collect(); let mut left = M;
            'fill: loop { for (k, p) in st.iter_mut().enumerate() { let c = loop { let c = (p.0 + p.2 * p.1) % M; p.2 += 1; if t[c] == usize::MAX { break c; } }; t[c] = k; left -= 1; if left == 0 { break 'fill; } } }
            l.table = t;
        }
        l
    }
    pub fn pick(&mut self, s: &[Srv], key: &str, rnd: &mut Rng) -> usize {
        let low = |f: &dyn Fn(&Srv) -> f64| { let mut a = 0; for b in 1..s.len() { if f(&s[b]) < f(&s[a]) { a = b; } } a };
        let any = |r: &mut Rng| (r.next() * s.len() as f64) as usize;
        match self.algo.as_str() {
            "random" => any(rnd),
            "wrr" => { let t: f64 = s.iter().map(|q| q.w).sum(); let mut b = 0; for i in 0..s.len() { self.cur[i] += s[i].w; if self.cur[i] > self.cur[b] { b = i; } } self.cur[b] -= t; b }
            "least" => low(&|q| q.conns),
            "ewma" => low(&|q| q.ms * (q.conns + 1.0)),
            "p2c" => { let a = any(rnd); let b = any(rnd); if s[b].conns < s[a].conns { b } else { a } }
            "iphash" => hash(key) as usize % s.len(),
            "ring" => { let x = hash(key); let i = self.ring.partition_point(|r| r.0 < x); self.ring[i % self.ring.len()].1 }
            "hrw" => { let f = |i: usize| hash(&format!("{}|{}", s[i].id, key)); let mut a = 0; for b in 1..s.len() { if f(b) > f(a) { a = b; } } a }
            "maglev" => self.table[hash(key) as usize % self.table.len()],
            _ => { let k = self.i % s.len(); self.i += 1; k }
        }
    }
}
/// what share of the traffic each server gets
pub fn shares(algo: &str, servers: &[Srv]) -> Vec<f64> {
    let mut rnd = Rng::new(5); let mut s: Vec<Srv> = servers.iter().map(|q| Srv { conns: 0.0, ms: 5.0, got: 0, ..q.clone() }).collect(); let mut lb = Lb::new(algo, &s); let cap: f64 = s.iter().map(|q| q.w).sum(); const N: usize = 600;
    for _ in 0..N { let key = format!("user{}", (rnd.next().powf(1.6) * 240.0) as u32); let k = lb.pick(&s, &key, &mut rnd); s[k].got += 1; s[k].conns += 1.0; for q in s.iter_mut() { q.conns = (q.conns - q.w / cap * 1.15).max(0.0); q.ms = 5.0 * (1.0 + q.conns / q.w); } }
    s.iter().map(|q| q.got as f64 / N as f64).collect()
}
/// how many keys change server when one more joins
pub fn moved(algo: &str, n: usize) -> f64 {
    let mk = |k: usize| (0..k).map(|i| Srv::new(&format!("s{i}"), 1.0)).collect::<Vec<_>>(); let (a, b) = (mk(n), mk(n + 1)); let (mut la, mut lb) = (Lb::new(algo, &a), Lb::new(algo, &b)); let (mut ra, mut rb) = (Rng::new(3), Rng::new(3)); let mut m = 0;
    for i in 0..2000 { let k = format!("k{i}"); if la.pick(&a, &k, &mut ra) != lb.pick(&b, &k, &mut rb) { m += 1; } } m as f64 / 2000.0
}

// ---- what a cache throws away
/// a set that remembers the order things came in
#[derive(Default)]
struct Line { at: HashMap<u32, u64>, by: BTreeMap<u64, u32>, n: u64 }
impl Line {
    fn has(&self, k: u32) -> bool { self.at.contains_key(&k) }
    fn add(&mut self, k: u32) { if !self.has(k) { self.n += 1; self.at.insert(k, self.n); self.by.insert(self.n, k); } }
    fn del(&mut self, k: u32) -> bool { match self.at.remove(&k) { Some(t) => { self.by.remove(&t); true } None => false } }
    fn first(&self) -> Option<u32> { self.by.values().next().copied() }
    fn len(&self) -> usize { self.at.len() }
}
/// `seen` returns true when the key was in the cache
pub trait Policy { fn seen(&mut self, k: u32) -> bool; }
struct Random { cap: usize, m: HashMap<u32, usize>, a: Vec<u32>, r: Rng }
impl Policy for Random { fn seen(&mut self, k: u32) -> bool { if self.m.contains_key(&k) { return true; } if self.a.len() < self.cap { self.m.insert(k, self.a.len()); self.a.push(k); } else { let i = (self.r.next() * self.cap as f64) as usize; self.m.remove(&self.a[i]); self.a[i] = k; self.m.insert(k, i); } false } }
struct Order { cap: usize, l: Line, touch: bool }
impl Policy for Order { fn seen(&mut self, k: u32) -> bool { if self.l.has(k) { if self.touch { self.l.del(k); self.l.add(k); } return true; } if self.l.len() >= self.cap { if let Some(o) = self.l.first() { self.l.del(o); } } self.l.add(k); false } }
struct Clock { at: HashMap<u32, usize>, k: Vec<Option<u32>>, b: Vec<bool>, p: usize }
impl Policy for Clock { fn seen(&mut self, k: u32) -> bool { if let Some(&i) = self.at.get(&k) { self.b[i] = true; return true; } let n = self.k.len(); while self.b[self.p] { self.b[self.p] = false; self.p = (self.p + 1) % n; } if let Some(o) = self.k[self.p] { self.at.remove(&o); } self.k[self.p] = Some(k); self.at.insert(k, self.p); self.p = (self.p + 1) % n; false } }
struct Lfu { cap: usize, f: HashMap<u32, u32>, l: Line }
impl Policy for Lfu { fn seen(&mut self, k: u32) -> bool { let n = self.f.entry(k).or_insert(0); *n += 1; if self.l.has(k) { return true; } if self.l.len() >= self.cap { let mut w = None; let mut low = u32::MAX; for (i, q) in self.l.by.values().enumerate() { let c = self.f[q]; if c < low { low = c; w = Some(*q); } if i >= 48 { break; } } if let Some(w) = w { self.l.del(w); } } self.l.add(k); false } }
#[derive(Default)]
struct S3 { cap: usize, small: usize, s: VecDeque<u32>, m: VecDeque<u32>, c: HashMap<u32, u32>, ins: HashSet<u32>, g: Line }
impl S3 { fn main(&mut self, k: u32, count: u32) { while self.m.len() >= self.cap - self.small { let o = self.m.pop_front().unwrap(); let c = self.c[&o]; if c > 0 { self.c.insert(o, c - 1); self.m.push_back(o); } else { self.c.remove(&o); } } self.c.insert(k, count); self.m.push_back(k); } }
impl Policy for S3 {
    fn seen(&mut self, k: u32) -> bool {
        if let Some(c) = self.c.get_mut(&k) { *c = if self.ins.contains(&k) { *c + 1 } else { (*c + 1).min(3) }; return true; }
        if self.g.del(k) { self.main(k, 0); } else { if self.s.len() >= self.small { let o = self.s.pop_front().unwrap(); self.ins.remove(&o); let c = self.c.remove(&o).unwrap(); if c > 0 { self.main(o, 0); } else { self.g.add(o); if self.g.len() > self.cap { let f = self.g.first().unwrap(); self.g.del(f); } } } self.s.push_back(k); self.ins.insert(k); self.c.insert(k, 0); }
        false
    }
}
pub fn policy(name: &str, cap: usize) -> Box<dyn Policy> {
    match name { "random" => Box::new(Random { cap, m: HashMap::new(), a: vec![], r: Rng::new(2) }), "fifo" => Box::new(Order { cap, l: Line::default(), touch: false }), "clock" => Box::new(Clock { at: HashMap::new(), k: vec![None; cap], b: vec![false; cap], p: 0 }), "lfu" => Box::new(Lfu { cap, f: HashMap::new(), l: Line::default() }), "s3fifo" => Box::new(S3 { cap, small: (cap / 10).max(1), ..Default::default() }), _ => Box::new(Order { cap, l: Line::default(), touch: true }) }
}
pub struct Zipf(Vec<f64>);
impl Zipf { pub fn new(n: usize, s: f64) -> Self { let mut t = 0.0; Zipf((1..=n).map(|i| { t += 1.0 / (i as f64).powf(s); t }).collect()) } pub fn pick(&self, r: &mut Rng) -> usize { let x = r.next() * self.0.last().unwrap(); self.0.partition_point(|c| *c < x).min(self.0.len() - 1) } }
/// skewed traffic, with someone reading everything once in the middle
fn trace() -> Vec<u32> { let mut r = Rng::new(9); let z = Zipf::new(4000, 0.9); (0..16000).map(|i| if i > 7000 && i < 9000 { 10000 + i } else { z.pick(&mut r) as u32 }).collect() }
pub fn hit_rate(name: &str, cap: usize) -> f64 {
    thread_local!(static MEMO: std::cell::RefCell<HashMap<(String, usize), f64>> = Default::default());
    let key = (name.to_string(), cap); if let Some(v) = MEMO.with(|m| m.borrow().get(&key).copied()) { return v; }
    let t = trace(); let mut p = policy(name, cap); let n = t.iter().filter(|k| p.seen(**k)).count(); let v = n as f64 / t.len() as f64; MEMO.with(|m| m.borrow_mut().insert(key, v)); v
}
