//! What can be built. Prices are per month and capacities per second, of the right order for real machines.
use crate::data;
use crate::json::Json;
use std::sync::OnceLock;

macro_rules! kinds { ($($v:ident $n:literal),*) => {
    #[derive(Clone, Copy, PartialEq, Eq, Debug, Hash, PartialOrd, Ord)] #[repr(u8)] pub enum Kind { $($v),* }
    impl Kind { pub const ALL: &'static [Kind] = &[$(Kind::$v),*]; pub fn id(self) -> &'static str { match self { $(Kind::$v => $n),* } } pub fn parse(s: &str) -> Option<Kind> { match s { $($n => Some(Kind::$v),)* _ => None } } pub const fn bit(self) -> u32 { 1 << self as u32 } }
} }
kinds!(Home "home", Home2 "home2", Office "office", Mobile "mobile", Switch "switch", Router "router", Landing "landing", Dns "dns", Server "server", Lb "lb", Cache "cache", Db "db", Replica "replica", Nosql "nosql", Object "object", Cdn "cdn", Docker "docker", K8s "k8s", Queue "queue", Worker "worker", Gateway "gateway", Vault "vault", Search "search", Lake "lake", Gpu "gpu", Monitor "monitor", Power "power", Dc "dc");

pub const APPS: u32 = Kind::K8s.bit() | Kind::Docker.bit() | Kind::Server.bit() | Kind::Dc.bit();

/// a machine's settings: a handful of short words
#[derive(Clone, Default, Debug, PartialEq)]
pub struct Cfg(pub Vec<(String, String)>);
impl Cfg {
    pub fn get(&self, k: &str) -> &str { self.0.iter().find(|(n, _)| n == k).map(|(_, v)| v.as_str()).unwrap_or("") }
    pub fn num(&self, k: &str) -> f64 { self.get(k).parse().unwrap_or(0.0) }
    pub fn set(&mut self, k: &str, v: &str) { match self.0.iter_mut().find(|(n, _)| n == k) { Some(e) => e.1 = v.into(), None => self.0.push((k.into(), v.into())) } }
    pub fn from(j: &Json) -> Cfg { Cfg(j.obj().iter().map(|(k, v)| (k.clone(), v.text())).collect()) }
    pub fn merge(&mut self, j: &Json) { for (k, v) in j.obj() { self.set(k, &v.text()); } }
    pub fn json(&self) -> Json { Json::Obj(self.0.iter().map(|(k, v)| (k.clone(), Json::Str(v.clone()))).collect()) }
}

pub struct Opt { pub id: String, pub name: String, pub note: String, pub mine: bool }
pub struct Group { pub key: String, pub name: String, pub opts: Vec<Opt> }
pub struct Def { pub name: String, pub about: String, pub client: bool, pub pass: bool, pub foot: (i32, i32), pub cfg: Cfg, pub groups: Vec<Group> }

pub fn def(k: Kind) -> &'static Def {
    static D: OnceLock<Vec<Def>> = OnceLock::new();
    &D.get_or_init(|| {
        let j = data::kinds();
        Kind::ALL.iter().map(|k| {
            let d = j.get(k.id());
            Def { name: d.get("name").str().into(), about: d.get("about").str().into(), client: d.get("client").yes(), pass: d.get("pass").yes(), foot: (d.get("foot").at(0).num() as i32, d.get("foot").at(1).num() as i32), cfg: Cfg::from(d.get("cfg")), groups: d.get("groups").arr().iter().map(|g| Group { key: g.get("key").str().into(), name: g.get("name").str().into(), opts: g.get("opts").arr().iter().map(|o| Opt { id: o.get("id").text(), name: o.get("name").str().into(), note: o.get("note").str().into(), mine: o.get("need").str() == "mine" }).collect() }).collect() }
        }).collect()
    })[k as usize]
}

pub fn cost(k: Kind, c: &Cfg) -> f64 {
    match k {
        Kind::Home | Kind::Home2 | Kind::Office | Kind::Mobile => 0.0,
        Kind::Switch => 10.0, Kind::Router => 40.0, Kind::Landing => 400.0, Kind::Dns => 5.0,
        Kind::Server => (match c.get("size") { "S" => 20.0, "M" => 140.0, "L" => 620.0, _ => 2600.0 }) + match c.get("disk") { "hdd" => 0.0, "ssd" => 15.0, _ => 45.0 },
        Kind::Lb | Kind::Gateway | Kind::Worker | Kind::Monitor => 60.0,
        Kind::Cache => match c.get("size") { "S" => 40.0, "M" => 90.0, _ => 260.0 },
        Kind::Db => 180.0 * c.num("shards"), Kind::Replica => 140.0, Kind::Nosql => 260.0, Kind::Object => 40.0, Kind::Cdn => 50.0, Kind::Docker => 320.0,
        Kind::K8s => 75.0 + 140.0 * c.num("nodes"), Kind::Queue => 70.0, Kind::Vault => 30.0, Kind::Search => 160.0, Kind::Lake => 220.0, Kind::Gpu => 2400.0, Kind::Power => 200.0, Kind::Dc => 1800.0,
    }
}
pub fn cap(k: Kind, c: &Cfg, pods: f64) -> f64 {
    let v = match k {
        Kind::Home | Kind::Home2 | Kind::Office | Kind::Mobile => 1e9,
        Kind::Switch => 4e5, Kind::Router | Kind::Landing => 2e5, Kind::Dns | Kind::Cdn | Kind::Lake => 1e5,
        Kind::Server => (match c.get("size") { "S" => 240.0, "M" => 900.0, "L" => 3200.0, _ => 9000.0 }) * match c.get("model") { "process" => 1.0, "thread" => 1.25, _ => 1.6 },
        Kind::Lb => 6e4, Kind::Cache => 9e4, Kind::Db => 1000.0 * c.num("shards"), Kind::Replica => 1000.0, Kind::Nosql => 6000.0, Kind::Object => 4e4,
        Kind::Docker => 700.0 * c.num("n"), Kind::K8s => 260.0 * pods, Kind::Queue | Kind::Gateway => 5e4, Kind::Worker => 130.0, Kind::Vault => 2e4, Kind::Search => 5000.0,
        Kind::Gpu => match c.get("batch") { "one" => 60.0, "static" => 220.0, _ => 420.0 }, Kind::Monitor | Kind::Power => 1e6, Kind::Dc => 14000.0,
    };
    v.max(1.0)
}
/// the picture a machine wears
pub fn sprite(k: Kind, c: &Cfg) -> &'static str {
    if k == Kind::Server { return match c.get("size") { "S" => "server_s", "M" => "server_m", "L" => "server_l", _ => "server_xl" }; }
    k.id()
}
/// what a protocol costs the machine, and how many trips one screen takes
pub fn api(a: &str) -> (f64, f64) { match a { "soap" => (1.7, 2.0), "graphql" => (1.3, 1.0), "grpc" => (0.62, 1.0), "ws" => (0.8, 1.0), _ => (1.0, 3.0) } }

macro_rules! classes { ($($v:ident $n:literal $cpu:literal $shape:literal),*) => {
    #[derive(Clone, Copy, PartialEq, Eq, Debug)] #[repr(u8)] pub enum Class { $($v),* }
    impl Class { pub fn id(self) -> &'static str { match self { $(Class::$v => $n),* } } pub fn parse(s: &str) -> Option<Class> { match s { $($n => Some(Class::$v),)* _ => None } } pub fn cpu(self) -> f64 { match self { $(Class::$v => $cpu),* } } pub fn shape(self) -> u8 { match self { $(Class::$v => $shape),* } } }
} }
classes!(Static "static" 0.35 2, Read "read" 1.0 0, Write "write" 1.25 1, Search "search" 1.1 4, Live "live" 0.5 5, Job "job" 0.4 3, Upload "upload" 1.6 1, Infer "infer" 0.4 4, Flood "flood" 0.8 5, Get "get" 0.3 0, Copy "copy" 0.3 0, Rpc "rpc" 0.3 0);
