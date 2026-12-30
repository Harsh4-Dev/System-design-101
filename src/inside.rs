//! Looking inside. The world clears, the machine is set in the middle with its lid off, and every named part opens into
//! something finer: architecture, then module, then the algorithm at work.
use crate::{app::*, data, json::Json, kinds::{def, sprite, Kind}, live::{live, Live, Map}, render::Put, spr, ui::{button, icon}, util::*, web::*};

type Data = &'static Json;
#[derive(Default)]
pub struct Inside {
    root: Option<El>, see: Option<El>, foot: Option<El>, paper: Option<El>, list: Option<El>, tags: Vec<(El, El, f64, f64)>,
    node: Option<String>, kind: Option<Kind>, head: String, path: Vec<Data>, ids: Vec<String>, art: Option<u16>, side: Option<u16>,
    pic: Option<Box<dyn Live>>, map: bool, taps: bool, t0: f64, deep: bool, at: Option<usize>, want: Option<String>, goal: Option<Vec<String>>, seen: std::collections::HashSet<String>, dim: (f64, f64, f64), px: (u32, u32),
}
pub fn shelf(k: Kind) -> &'static str { match k { Kind::Home2 | Kind::Office | Kind::Mobile => "home", k => k.id() } }
fn tail(ids: &[String]) -> String { ids.iter().map(|i| format!("/{i}")).collect() }

impl App {
    /// "lb", "lb/algo", or the name of a machine on the map
    pub fn open(&mut self, p: &str) {
        let mut q = p.split('/'); let head = q.next().unwrap_or("").to_string(); let n = self.st.node(&self.g, &head).map(|n| (n.id.clone(), n.kind, n.x, n.y)); let Some(kind) = n.as_ref().map(|n| n.1).or_else(|| Kind::parse(&head)) else { return }; let lib = data::library().get(shelf(kind)); if lib.null() { return; }
        self.close_desk(); self.shut(); let mut i = Inside { node: n.as_ref().map(|n| n.0.clone()), kind: Some(kind), head, path: vec![lib], ..Default::default() }; for id in q { let k = i.path[i.path.len() - 1].get("parts").get(id); if k.null() { break; } i.path.push(k); i.ids.push(id.into()); }
        i.goal = self.inn_goal(&i); self.r.ask(4); self.from = match &n { Some(n) => { let (x, y) = self.screen(n.2, n.3); (x, y - 40.0) } None => (self.r.view.0 / 2.0, self.r.view.1 / 2.0) }; self.select(None); self.placing = None; self.hover = None; self.mode = Mode::Inside; self.note("seen", kind.id(), Json::Num(1.0)); for e in [&self.ui.voice, &self.ui.dock, &self.ui.dials] { crate::ui::hide(e, true); }
        if let Some(e) = query("#inside") { e.remove(); } let r = create_element("section"); r.set_attr("id", "inside"); r.set_attr("role", "dialog"); r.set_attr("aria-label", &format!("Inside the {}", def(kind).name)); r.style().set("opacity", "0"); r.style().set("transition", "opacity .6s .25s"); self.ui.root.append(&r); let e = r.clone(); frame(move |_| frame(move |_| e.style().set("opacity", "1"))); i.root = Some(r); self.inn = i; self.inn_draw();
    }
    /// the part the story wants to be seen, if it is in this machine
    fn inn_goal(&self, i: &Inside) -> Option<Vec<String>> { let l = self.st.step().get("look").opt()?; if self.st.visited.contains(l) { return None; } let mut q = l.split('/'); let h = q.next()?; (h == i.head || Some(h) == i.kind.map(|k| k.id()) || self.st.node(&self.g, h).map(|n| n.id.clone()) == i.node).then(|| q.map(String::from).collect()) }
    fn inn_reached(&self) -> bool { self.inn.goal.as_ref().is_some_and(|g| self.inn.seen.contains(&g.join("/"))) }
    /// where the button in the corner leads: to the part the story wants, then to the next part not seen yet, and at last back out
    fn inn_on(&self) -> Option<(String, String)> {
        let i = &self.inn; let root = *i.path.first()?; let name = |p: &[String]| { let mut q = root; for k in p { q = q.get("parts").get(k); } (p.join("/"), q.get("name").str().to_string()) };
        if let (Some(g), false) = (&i.goal, self.inn_reached()) { let k = g.iter().zip(&i.ids).take_while(|(a, b)| a == b).count(); return Some(name(&g[..(k + 1).min(g.len())])); }
        let top = i.goal.clone().unwrap_or_default(); if i.goal.is_some() && i.ids.len() <= top.len() { return None; } let mut all = vec![]; fn walk(q: Data, p: Vec<String>, all: &mut Vec<Vec<String>>) { for (k, v) in q.get("parts").obj() { let mut n = p.clone(); n.push(k.clone()); all.push(n.clone()); walk(v, n, all); } } let mut q = root; for k in &top { q = q.get("parts").get(k); } walk(q, top, &mut all);
        let at = all.iter().position(|p| *p == i.ids).map_or(0, |k| k + 1); all[at..].iter().find(|p| !i.seen.contains(&p.join("/"))).map(|p| name(p))
    }
    fn inn_at(&mut self, p: &str) { self.inn.path.truncate(1); self.inn.ids.clear(); for id in p.split('/').filter(|s| !s.is_empty()) { let k = self.inn.path[self.inn.path.len() - 1].get("parts").get(id); if k.null() { break; } self.inn.path.push(k); self.inn.ids.push(id.into()); } self.inn_draw(); }
    /// the page as words: what it is, and how to read its picture
    pub fn inn_words(&self) -> Option<(String, String)> { let q = self.inn.path.last()?; Some((q.get("say").str().into(), q.get("see").str().into())) }
    /// still on the way to the part the story wants
    pub fn inn_towards(&self) -> bool { self.inn.goal.is_some() && !self.inn_reached() }
    /// the way on, as the keyboard takes it
    pub fn inn_next(&mut self) { match self.inn_on() { Some((p, _)) => self.inn_at(&p), None => self.close_inside() } }
    pub fn up(&mut self) { if self.inn.path.len() > 1 { let n = self.inn.path.len() - 2; self.inn_to(n) } else { self.close_inside() } }
    fn inn_to(&mut self, i: usize) { self.inn.path.truncate(i + 1); self.inn.ids.truncate(i); self.inn_draw(); }
    fn inn_go(&mut self, id: &str) { let Some(q) = self.inn.path.last() else { return }; let k = q.get("parts").get(id); if k.null() { return; } self.inn.path.push(k); self.inn.ids.push(id.into()); self.inn_draw(); }
    pub fn close_inside(&mut self) { let Some(r) = self.inn.root.take() else { return }; self.inn = Inside::default(); if self.mode == Mode::Inside { self.mode = Mode::Play; } r.style().set("transition", "opacity .3s"); r.style().set("opacity", "0"); r.style().set("pointer-events", "none"); r.set_attr("id", "gone"); later(320, move || r.remove()); if self.st.live { if self.st.answered || self.ui.step == (self.st.ch, self.st.i) { crate::ui::hide(&self.ui.voice, false); self.dock(); self.dial_row(); } else { self.step_ui(); } } self.g.sim.resplit(); }
    /// what the story asked to see and is not reached yet: the next part on the way there
    fn inn_wanted(&self) -> Option<String> { let l = self.st.step().get("look").opt()?; if self.st.visited.contains(l) { return None; } let mut q = l.split('/'); let h = q.next()?; let i = &self.inn; if h != i.head && Some(h) != i.kind.map(|k| k.id()) && self.st.node(&self.g, h).map(|n| n.id.clone()) != i.node { return None; } let r: Vec<&str> = q.collect(); if i.ids.iter().enumerate().any(|(k, v)| r.get(k) != Some(&v.as_str())) { return None; } r.get(i.ids.len()).map(|s| s.to_string()) }
    fn inn_draw(&mut self) {
        let t = tail(&self.inn.ids); let kind = self.inn.kind.unwrap_or(Kind::Home); self.inn.seen.insert(self.inn.ids.join("/")); for h in [Some(self.inn.head.clone()), Some(kind.id().to_string()), self.inn.node.clone()].into_iter().flatten() { self.st.visited.insert(h + &t); } self.note("read", &format!("{}{t}", kind.id()), Json::Num(1.0));
        let q = self.inn.path[self.inn.path.len() - 1]; let parts = q.get("parts"); let top = self.inn.path.len() == 1; let want = self.inn_wanted(); let art = q.get("art").opt().and_then(spr::named); let node = self.inn.node.as_ref().and_then(|n| self.g.sim.get(n)); let cfg = node.map(|n| n.cfg.clone()).unwrap_or_else(|| def(kind).cfg.clone()); self.inn.art = art; self.inn.side = (top && art.is_none()).then(|| spr::named(sprite(kind, &cfg))).flatten(); self.inn.t0 = self.time; self.inn.deep = false; self.inn.at = None; self.inn.tags.clear(); self.inn.list = None; self.inn.want = want.clone(); self.inn.px = (0, 0);
        let mut nav = String::new(); let last = self.inn.path.len() - 1; for (i, p) in self.inn.path.iter().enumerate() { let n = esc(p.get("name").opt().unwrap_or(&def(kind).name)); nav += &if i < last { format!("{}<span>›</span>", button("in-to", &i.to_string(), "", "", &n)) } else { format!("<b>{n}</b>") }; }
        let Some(root) = self.inn.root.clone() else { return }; root.set_html(&format!("<header>{}<nav>{nav}</nav></header><div class=\"see\"><canvas aria-label=\"{}\"></canvas></div><footer glass></footer>", button("in-up", "", "round", "glass aria-label=\"Back\"", &icon("back")), esc(q.get("say").str())));
        let (see, foot, paper) = (root.query(".see"), root.query("footer"), root.query("canvas")); let Some(s) = &see else { return }; if let Some(p) = &paper { self.pen.on(p.context("2d", &wasm_bindgen::JsValue::UNDEFINED).into()); }
        let l = q.get("list").arr(); if !l.is_empty() { let key = q.get("opt").str(); let cur = node.filter(|_| !key.is_empty()).map(|n| n.cfg.get(key).to_string()); let at = cur.and_then(|c| l.iter().position(|r| !r.at(4).null() && r.at(4).text() == c)).unwrap_or_else(|| q.get("at0").num_or(l.len() as f64 - 1.0) as usize); self.inn.at = Some(at); let b = create_element("div"); b.set_class("years"); let h: String = l.iter().enumerate().map(|(i, r)| button("in-row", &i.to_string(), if i == at { "on" } else { "" }, "", &format!("<small>{}</small>{}{}", esc(&r.at(0).text()), esc(&r.at(1).text()), if r.at(2).str().is_empty() { String::new() } else { format!("<span>{}</span>", esc(r.at(2).str())) }))).collect(); b.set_html(&h); s.append(&b); self.inn.list = Some(b); }
        if let Some(a) = art { let marks = self.r.pics[a as usize].marks.clone(); for (id, x, y) in marks { let p = parts.get(&id); if p.null() { continue; } let n = p.get("name").str(); let b = create_element("button"); b.set_class(if want.as_deref() == Some(&id) { "pin new" } else { "pin" }); b.set_attr("aria-label", n); let t = create_element("button"); t.set_class("tag big"); t.set_text(n); for e in [&b, &t] { e.set_attr("type", "button"); e.set_attr("data-do", "in-go"); e.set_attr("data-a", &id); s.append(e); } self.inn.tags.push((b, t, x, y)); } }
        self.inn.see = see.clone(); self.inn.foot = foot; self.inn.paper = paper; let row = self.inn.at.map(|i| l[i].at(3)).filter(|l| !l.null()); self.inn_show(row); self.inn_foot(); self.ui.fresh(); self.tell_page();
    }
    /// put a picture on the page: the row's own, the part's, or the map of its parts
    fn inn_show(&mut self, row: Option<Data>) {
        let q = self.inn.path[self.inn.path.len() - 1]; let l = row.unwrap_or(q.get("live")); self.inn.map = false; self.inn.pic = if !l.null() { live(l) } else if q.has("map") && self.inn.art.is_none() { self.inn.map = true; Some(Box::new(Map::new(q.get("map").str(), q.get("parts"), self.inn.want.clone()))) } else { None };
        self.inn.t0 = self.time; self.inn.taps = self.inn.pic.as_ref().is_some_and(|p| !p.hint().is_empty()); if let Some(c) = &self.inn.paper { c.classes().toggle("can", self.inn.taps); }
    }
    fn inn_foot(&self) {
        let i = &self.inn; let (Some(q), Some(f)) = (i.path.last(), &i.foot) else { return }; let shown: Vec<&str> = i.art.map(|a| self.r.pics[a as usize].marks.iter().map(|m| m.0.as_str()).collect()).unwrap_or_default(); let mut row = String::new(); if !i.map { for (k, p) in q.get("parts").obj() { if !shown.contains(&k.as_str()) { row += &button("in-go", k, if i.want.as_ref() == Some(k) { "chip ask" } else { "chip" }, "", &esc(p.get("name").str())); } } }
        for c in many(q.get("code")) { if let Some(d) = data::challenge(c.str()) { row += &button("code", c.str(), "chip", "", &format!("{{ }} {}", esc(d.get("title").str()))); } } let deep = q.get("deep").arr(); if !deep.is_empty() { row += &button("in-deep", "", "plain", if i.deep { "aria-expanded=\"true\"" } else { "aria-expanded=\"false\"" }, if i.deep { "Less" } else { "Deeper" }); } let hint = i.pic.as_ref().map(|p| p.hint()).filter(|_| { let s = q.get("see").str(); !s.starts_with("Tap") && !s.contains(" Tap ") && !s.contains(" tap ") }).unwrap_or(""); if !hint.is_empty() { row += &format!("<span class=\"plain hint\">{hint}</span>"); }
        let d = if i.deep { format!("<ul class=\"deep\">{}</ul>", deep.iter().map(|d| format!("<li>{}</li>", esc(d.str()))).collect::<String>()) } else { String::new() }; let see = q.get("see").str(); let see = if see.is_empty() { String::new() } else { format!("<p class=\"look\">{}<span>{}</span></p>", icon("look"), esc(see)) };
        let on = self.inn_on(); let home = if i.goal.is_some() { "Continue" } else { "Back to town" }; let out = |c: &str, t: &str| button("in-out", "", c, "", t); let way = match &on { Some((p, n)) => format!("{}{}", if i.goal.is_none() || self.inn_reached() { out("text", home) } else { String::new() }, button("in-at", p, "pill", "", &format!("{} {}", esc(n), icon("next")))), None => out("pill", &format!("{home} {}", icon("next"))) };
        f.set_html(&format!("<p>{}</p>{see}{d}<div class=\"parts\">{row}<span class=\"way\">{way}</span></div>", esc(q.get("say").str())));
    }
    pub fn act_inside(&mut self, d: &str, a: &str) -> bool {
        match d { "in-up" => self.up(), "in-to" => self.inn_to(a.parse().unwrap_or(0)), "in-go" => self.inn_go(a), "in-at" => self.inn_at(a), "in-out" => self.close_inside(), "in-deep" => { self.inn.deep = !self.inn.deep; self.inn_foot(); }
            "in-row" => { let k: usize = a.parse().unwrap_or(0); let Some(q) = self.inn.path.last().copied() else { return true }; self.inn.at = Some(k); if let Some(b) = &self.inn.list { let l = b.query_all("button"); for i in 0..l.length() { if let Some(e) = l.item(i) { e.classes().toggle("on", i as usize == k); } } }
                let r = q.get("list").at(k); let l = r.at(3); self.inn_show((!l.null()).then_some(l)); self.inn_foot(); let key = q.get("opt").str(); let (Some(n), Some(kind)) = (self.inn.node.clone(), self.inn.kind) else { return true }; if !key.is_empty() && !r.at(4).null() && self.st.is_open(kind, key) { let v = r.at(4).text(); if def(kind).groups.iter().any(|g| g.key == key && g.opts.iter().any(|o| o.id == v)) { self.st.set(&mut self.g, &n, key, &v); self.g.sim.resplit(); } } }
            _ => return false } true
    }
    /// where the pointer is on the picture, in the picture's own measure
    fn inn_point(&self, x: f64, y: f64) -> Option<(f64, f64)> { let b = self.inn.see.as_ref()?.rect(); let d = self.inn.dim; (d.2 > 0.0).then(|| ((x - b.left() - d.0) / d.2, (y - b.top() - d.1) / d.2)) }
    pub fn tap_inside(&mut self, x: f64, y: f64) { let Some((x, y)) = self.inn_point(x, y) else { return }; let go = self.inn.pic.as_ref().filter(|_| self.inn.map).and_then(|p| p.at(x, y)); if let Some(id) = go { self.inn_go(&id); } else if let Some(p) = &mut self.inn.pic { p.tap(x, y, &self.pen); } }
    pub fn over_inside(&mut self, x: f64, y: f64) { if !self.inn.map { return; } let on = self.inn_point(x, y).is_some_and(|(x, y)| self.inn.pic.as_ref().is_some_and(|p| p.at(x, y).is_some())); if let Some(c) = &self.inn.paper { c.classes().toggle("can", on); } }
    /// the lifted machine goes to the ink engine, the diagram to its own sheet
    pub fn inside_frame(&mut self, dt: f64) {
        self.sc.stage.clear(); let (Some(see), true) = (self.inn.see.clone(), self.mode == Mode::Inside) else { return }; let b = see.rect(); let (vw, vh) = self.r.view; let wide = vw > 760.0; let listed = self.inn.list.is_some(); let t = self.time - self.inn.t0;
        let big = self.inn.art.is_some(); if let Some(s) = self.inn.art.or(self.inn.side).filter(|_| big || vw >= 900.0) {
            let q = &self.r.pics[s as usize]; if q.w > 0.0 { let (bw, bh) = if big { (b.width() - if listed && wide { 250.0 } else { 0.0 }, b.height() - if listed && !wide { 70.0 } else { 0.0 }) } else { (b.width() * 0.26, b.height()) }; let (w, h) = (q.w / q.s, q.h / q.s); let k = (bw / w).min(bh / h).min(if big { 2.6 } else { 1.7 }) * if big { 0.97 } else { 0.94 }; let (x0, y0) = (b.left() + (bw - w * k) / 2.0, b.top() + (bh - h * k) / 2.0);
                for (p, l, mx, my) in &self.inn.tags { let (x, y) = (x0 + mx / q.s * k - b.left(), y0 + my / q.s * k - b.top()); p.style().set("transform", &format!("translate({x:.1}px,{y:.1}px)")); l.style().set("transform", &format!("translate({x:.1}px,{:.1}px)", y + if wide { 14.0 } else { 10.0 })); }
                self.sc.stage.push(Put { s, x: x0 + q.px / q.s * k - vw / 2.0, y: y0 + q.py / q.s * k - vh / 2.0, size: k, bloom: (t * 1.1 / self.speed + 0.02).min(1.0), seed: 0.4, busy: 0.5, ..Default::default() }); }
        }
        let Some(paper) = self.inn.paper.clone() else { return }; let off = if self.inn.side.is_some() && vw >= 900.0 { b.width() * 0.26 } else { 0.0 }; let (right, low) = (if listed && wide { 244.0 } else { 0.0 }, if listed && !wide { 96.0 } else { 0.0 }); let (w, h, d) = (b.width(), b.height(), dpr().min(2.0)); let px = ((w * d).round().max(1.0) as u32, (h * d).round().max(1.0) as u32); if px != self.inn.px { self.inn.px = px; paper.set_width(px.0); paper.set_height(px.1); }
        let Some(p) = &mut self.inn.pic else { return }; if !self.pen.ready() { return; } let c = self.pen.c(); c.set_transform(1.0, 0.0, 0.0, 1.0, 0.0, 0.0); c.clear_rect(0.0, 0.0, px.0 as f64, px.1 as f64); let (rw, rh) = (w - off - right, h - low); if rw < 60.0 || rh < 60.0 { return; } let k = clamp((rw / 860.0).min(rh / 430.0), 0.76, 1.5); let (mw, mh) = ((rw / k).min(1040.0), (rh / k).min(580.0)); let (ox, oy) = (off + (rw - mw * k) / 2.0, (rh - mh * k) / 2.0); self.inn.dim = (ox, oy, k); c.set_transform(d * k, 0.0, 0.0, d * k, ox * d, oy * d); self.pen.begin(mw, mh, self.dark); p.draw(&mut self.pen, t, dt);
    }
}
fn many(j: Data) -> Vec<Data> { match j { Json::Arr(a) => a.iter().collect(), Json::Null => vec![], j => vec![j] } }
