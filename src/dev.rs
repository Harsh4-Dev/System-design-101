//! `?dev`: the finished world at once, everything built and nothing hidden, to look around and to test. It never touches the player's own game.
use crate::{app::*, story, ui::hide, util::to_px, web::*};

/// the three shores of the last chapter: where, and what the button says
const SHORES: [(f64, f64, &str); 3] = [(-46.0, 47.0, "West"), (3.0, -3.0, "Home"), (46.0, -50.0, "East")];
/// machines that stand at the end of the last chapter, at the least
const ALL: usize = 40;

#[derive(Default)]
pub struct Dev { pub on: bool, pub bare: bool, there: bool, at: Option<(f64, f64)>, due: f64, face: String }
impl Dev { pub fn new() -> Self { Dev { on: option("dev").is_some(), ..Default::default() } } pub fn forget(&mut self) { self.at = None; } }

impl App {
    /// straight to the last step of the last chapter
    pub fn dev_begin(&mut self) { if !self.dev.on { return; } self.r.low = 0.05; let c = (0..).take_while(|c| !story::is_free(*c)).last().unwrap_or(0); self.dev.there = option("begin").is_some(); if !self.dev.there { self.begin(c, story::chapter(c).get("steps").arr().len() - 1, false); } }
    fn dev_go(&mut self, x: f64, y: f64, z: f64) { let (px, py) = to_px(x, y); self.view = [px, py, z.max(self.r.min_zoom())]; self.follow = false; self.select(None); }
    pub fn dev_act(&mut self, a: &str) {
        if !self.dev.on { return; } match a { "hide" => { self.dev.bare = !self.dev.bare; root().classes().toggle("bare", self.dev.bare); self.dev.face.clear(); } "hour" => { self.time += 3600.0; self.life.wind.step(3600.0); self.dev.due = 0.0; } "world" => { self.close_inside(); self.dev_go(0.0, 0.0, 0.0); } _ => if let Some(s) = a.parse::<usize>().ok().and_then(|i| SHORES.get(i)) { self.close_inside(); let z = if self.r.view.0 < 760.0 { 0.3 } else { 0.5 }; self.dev_go(s.0, s.1, z); } } self.dev_face();
    }
    /// the land is uncovered wherever the view goes; the numbers are written twice a second
    pub fn dev_tick(&mut self, real: f64) {
        if !self.dev.on || self.mode == Mode::Title { return; } let (x, y) = crate::util::to_tile(self.r.cam[0], self.r.cam[1]);
        if self.dev.at.is_none_or(|p| (p.0 - x).hypot(p.1 - y) > 50.0) { self.dev.at = Some((x, y)); self.w.borrow_mut().stain(x, y, 300.0); }
        if !self.dev.there && self.g.sim.nodes.len() >= ALL { self.dev.there = true; hide(&self.ui.voice, true); self.dev_go(0.0, 0.0, 0.0); self.r.cam = self.view; }
        self.dev.due -= real; if self.dev.due <= 0.0 { self.dev.due = 0.5; self.dev_face(); }
    }
    fn dev_face(&mut self) {
        let Some(e) = query("#dev") else { return }; let b = |a: &str, t: &str| format!("<button type=\"button\" data-do=\"dev\" data-a=\"{a}\">{t}</button>");
        let mut h = String::new(); if !self.dev.bare { h += &b("world", "Whole world"); for (i, s) in SHORES.iter().enumerate() { h += &b(&i.to_string(), s.2); } h += &b("hour", "+1 hour"); } h += &b("hide", if self.dev.bare { "Show" } else { "Hide" });
        if self.dev.face != h { self.dev.face = h.clone(); e.set_html(&(h + "<small></small>")); } hide(&e, false); let m = (self.time / 60.0) as i64; if let Some(s) = e.query("small") { s.set_text(&format!("{:.0} fps · {} machines · {}:{:02} h", 1.0 / self.fps.max(1e-4), self.g.sim.nodes.iter().filter(|n| !n.client()).count(), m / 60, m % 60)); }
    }
}
