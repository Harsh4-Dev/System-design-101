//! The pen every diagram is drawn with: brush lines that swell and thin, washes that pool at the rim, soft raised cards,
//! and the real machines of the world in small.
pub use crate::faces::face;
use crate::{faces::strokes, util::*};
use crate::web::*;
use std::{cell::{Cell, RefCell}, collections::HashMap, rc::Rc};

pub const TAU: f64 = std::f64::consts::TAU;
const TEXT: &str = "'Zen Kaku Gothic New','Segoe UI',sans-serif";
const CODE: &str = "'M PLUS 1 Code','Cascadia Code',Consolas,monospace";

#[derive(Clone, Copy, PartialEq)] pub enum At { L, C, R }
/// how words are set: size, side, how dark, weight, typewriter, light on dark, widest
#[derive(Clone, Copy)] pub struct T { pub size: f64, pub at: At, pub a: f64, pub bold: bool, pub code: bool, pub on: bool, pub max: f64 }
pub const T0: T = T { size: 15.0, at: At::C, a: 1.0, bold: false, code: false, on: false, max: 0.0 };
/// how a box is drawn: wash, outline, corner, line width, dashes, how far the wash stands, raised off the page
#[derive(Clone, Copy)] pub struct B { pub fill: f64, pub line: f64, pub r: f64, pub lw: f64, pub dash: Option<(f64, f64)>, pub level: f64, pub card: bool }
pub const B0: B = B { fill: 0.0, line: 1.0, r: 9.0, lw: 1.6, dash: None, level: 1.0, card: false };
thread_local! { /* texts that did not fit and were shortened: the tests ask for them */ pub static CUT: std::cell::RefCell<std::collections::BTreeSet<String>> = Default::default(); }

#[derive(Default)]
pub struct Pen { c: Option<Ctx>, pub w: f64, pub h: f64, dark: bool, art: Option<[Img; 2]>, ready: [Rc<Cell<bool>>; 2], signs: RefCell<HashMap<&'static str, Path2D>> }
impl Pen {
    pub fn on(&mut self, c: Ctx) { self.c = Some(c); if self.art.is_none() { let v: Vec<Img> = ["art/thumbs.webp", "art/thumbs-dark.webp"].iter().zip(&self.ready).map(|(s, r)| { let i = Img::new(); let r = r.clone(); i.set_onload(&call(move |_| r.set(true))); i.set_src(s); i }).collect(); self.art = v.try_into().ok(); } }
    pub fn c(&self) -> &Ctx { self.c.as_ref().expect("a page to draw on") }
    pub fn ready(&self) -> bool { self.c.is_some() }
    pub fn begin(&mut self, w: f64, h: f64, dark: bool) { self.w = w; self.h = h; self.dark = dark; }
    pub fn tone(&self, a: f64) -> String { let (bg, ink) = if self.dark { (17.0, 241.0) } else { (247.0, 20.0) }; let v = lerp(bg, ink, sat(a)).round(); format!("rgb({v},{v},{v})") }
    fn dash(&self, d: Option<(f64, f64)>) { self.c().dash(d.map(|d| vec![d.0, d.1]).unwrap_or_default()); }
    fn wob(x0: f64, y0: f64, x1: f64, y1: f64) -> f64 { (cell01(7, x0 as i32 * 31 + y0 as i32, x1 as i32 * 17 + y1 as i32) - 0.5) * ((x1 - x0).hypot(y1 - y0) * 0.016).min(5.0) }
    /// one stroke of the brush: thin where it lands, full in the middle
    pub fn line(&self, x0: f64, y0: f64, x1: f64, y1: f64, w: f64, a: f64) -> &Pen {
        let c = self.c(); let l = (x1 - x0).hypot(y1 - y0).max(0.01); let (nx, ny) = (-(y1 - y0) / l, (x1 - x0) / l); let k = Self::wob(x0, y0, x1, y1); let (mx, my) = ((x0 + x1) / 2.0 + nx * k, (y0 + y1) / 2.0 + ny * k);
        if w < 1.3 || l < 14.0 { c.set_stroke(&self.tone(a)); c.set_line(w); c.set_cap("round"); c.begin(); c.move_to(x0, y0); c.quad_to(mx, my, x1, y1); c.stroke(); return self; }
        let (s, m, e) = (w * 0.36, w * 1.08, w * 0.44); c.set_fill(&self.tone(a)); c.begin(); c.move_to(x0 + nx * s, y0 + ny * s); c.quad_to(mx + nx * m * 0.62, my + ny * m * 0.62, x1 + nx * e, y1 + ny * e); c.line_to(x1 - nx * e, y1 - ny * e); c.quad_to(mx - nx * m * 0.62, my - ny * m * 0.62, x0 - nx * s, y0 - ny * s); c.close(); c.fill(); self
    }
    pub fn dashed(&self, x0: f64, y0: f64, x1: f64, y1: f64, w: f64, a: f64, d: (f64, f64)) -> &Pen { let c = self.c(); c.set_stroke(&self.tone(a)); c.set_line(w); c.set_cap("round"); self.dash(Some(d)); c.begin(); c.move_to(x0, y0); c.line_to(x1, y1); c.stroke(); self.dash(None); self }
    pub fn path(&self, p: &[(f64, f64)], w: f64, a: f64, d: Option<(f64, f64)>) { if p.len() < 2 { return; } let c = self.c(); c.set_stroke(&self.tone(a)); c.set_line(w); c.set_join("round"); c.set_cap("round"); self.dash(d); c.begin(); for (i, q) in p.iter().enumerate() { if i == 0 { c.move_to(q.0, q.1) } else { c.line_to(q.0, q.1) } } c.stroke(); self.dash(None); }
    /// a wash under a line, down to y
    pub fn under(&self, p: &[(f64, f64)], y: f64, a: f64) { if p.len() < 2 { return; } let c = self.c(); c.set_fill(&self.tone(a)); c.begin(); c.move_to(p[0].0, y); for q in p { c.line_to(q.0, q.1); } c.line_to(p[p.len() - 1].0, y); c.close(); c.fill(); }
    pub fn head(&self, x: f64, y: f64, g: f64, w: f64, a: f64) { let r = 8.0 + w * 1.6; let c = self.c(); c.set_fill(&self.tone(a)); c.begin(); c.move_to(x, y); c.line_to(x - (g + 0.42).cos() * r, y - (g + 0.42).sin() * r); c.quad_to(x - g.cos() * r * 0.62, y - g.sin() * r * 0.62, x - (g - 0.42).cos() * r, y - (g - 0.42).sin() * r); c.close(); c.fill(); }
    pub fn arrow(&self, x0: f64, y0: f64, x1: f64, y1: f64, w: f64, a: f64) -> &Pen { self.line(x0, y0, x1, y1, w, a); self.head(x1, y1, (y1 - y0).atan2(x1 - x0), w, a); self }
    pub fn boxed(&self, x: f64, y: f64, w: f64, h: f64, b: B) -> &Pen {
        let c = self.c(); if w <= 0.0 || h <= 0.0 { return self; } let r = b.r.min(w / 2.0).min(h / 2.0); let shape = || { c.begin(); c.round_rect(x, y, w, h, r); };
        if b.card { shape(); c.set_fill(&self.tone(0.0)); let (d, l) = if self.dark { ("rgba(0,0,0,.6)", "rgba(255,255,255,.07)") } else { ("rgba(20,20,20,.20)", "rgba(255,255,255,1)") }; for (col, o, bl) in [(l, -5.0, 12.0), (d, 6.0, 18.0)] { c.set_shadow(col); c.set_blur(bl); c.set_shadow_x(o); c.set_shadow_y(o); c.fill(); } c.set_shadow("transparent"); c.set_blur(0.0); c.set_shadow_x(0.0); c.set_shadow_y(0.0); }
        let night = self.dark && b.card; shape(); c.set_fill(&self.tone(if night { 0.065 } else { 0.0 })); c.fill(); if night && b.fill == 0.0 { c.set_stroke(&self.tone(0.2)); c.set_line(1.0); c.stroke(); }
        if b.fill > 0.0 { let top = y + h * (1.0 - sat(b.level)); if w > 26.0 && h > 20.0 { c.save(); shape(); c.clip(); c.set_fill(&self.tone(b.fill)); c.fill_rect(x, top, w, y + h - top + 1.0); if b.fill > 0.08 { c.set_alpha(0.5); c.set_stroke(&self.tone((b.fill + 0.24).min(1.0))); c.set_line(5.0); shape(); c.stroke(); c.set_alpha(1.0); } if b.level < 1.0 { c.set_fill(&self.tone((b.fill + 0.35).min(1.0))); c.fill_rect(x, top, w, 2.2); } c.restore(); } else { c.set_fill(&self.tone(b.fill)); if b.level >= 1.0 { c.fill(); } else { c.fill_rect(x, top, w, y + h - top); } } }
        if b.line > 0.0 && !(b.card && b.fill == 0.0 && b.dash.is_none() && b.lw < 1.7) { shape(); c.set_stroke(&self.tone(b.line)); c.set_line(b.lw); self.dash(b.dash); c.stroke(); self.dash(None); } self
    }
    pub fn dot(&self, x: f64, y: f64, r: f64, fill: f64, line: f64) -> &Pen { let c = self.c(); c.begin(); c.arc(x, y, r.max(0.0), 0.0, TAU); c.set_fill(&self.tone(fill)); c.fill(); if line > 0.0 { c.set_stroke(&self.tone(line)); c.set_line(1.6); c.stroke(); } self }
    pub fn arc(&self, x: f64, y: f64, r: f64, a: f64, b: f64, w: f64, t: f64) { let c = self.c(); c.begin(); c.arc(x, y, r.max(0.0), a, b); c.set_stroke(&self.tone(t)); c.set_line(w); c.set_cap("butt"); c.stroke(); }
    pub fn cross(&self, x: f64, y: f64, r: f64, w: f64) { self.line(x - r, y - r, x + r, y + r, w, 1.0).line(x + r, y - r, x - r, y + r, w, 1.0); }
    pub fn wide(&self, s: &str, size: f64) -> f64 { let c = self.c(); c.set_font(&format!("400 {size}px {TEXT}")); c.measure(s).width() }
    pub fn text(&self, s: &str, x: f64, y: f64, t: T) -> &Pen {
        let c = self.c(); if t.a <= 0.02 || s.is_empty() { return self; } c.set_font(&format!("{} {}px {}", if t.bold { 700 } else { 400 }, t.size, if t.code { CODE } else { TEXT })); c.set_align(match t.at { At::L => "left", At::C => "center", At::R => "right" }); c.set_baseline("middle"); c.set_fill(&if t.on { self.tone(0.0) } else { self.tone(t.a) });
        let now = c.measure(s).width(); if t.max > 0.0 && now > t.max && t.size > 11.6 { // first a little smaller, then on two lines, and only then cut short
            let least = (t.size * 0.82).max(11.5); let size = t.size * t.max / now; if size >= least { return self.text(s, x, y, T { size: size * 0.995, max: 0.0, ..t }); }
            let l = self.wrap(s, 0.0, least); if l.len() == 2 { let up = least * 0.58; self.text(&l[0], x, y - up, T { size: least, ..t }); return self.text(&l[1], x, y + up, T { size: least, ..t }); } c.set_font(&format!("{} {least}px {}", if t.bold { 700 } else { 400 }, if t.code { CODE } else { TEXT })); }
        if t.max > 0.0 && c.measure(s).width() > t.max { CUT.with(|q| q.borrow_mut().insert(s.to_string())); let mut v: Vec<char> = s.chars().collect(); while v.len() > 2 { v.pop(); let q: String = v.iter().collect::<String>().trim_end().to_string() + "…"; if c.measure(&q).width() <= t.max { c.fill_text(&q, x, y); return self; } } } c.fill_text(s, x, y); self
    }
    /// words on a little label, so that lines behind them do not run through the letters
    pub fn label(&self, s: &str, x: f64, y: f64, t: T) { if t.a <= 0.02 || s.is_empty() { return; } let w = self.wide(s, t.size).min(if t.max > 0.0 { t.max } else { 1e9 }) + 12.0; let l = match t.at { At::L => x - 6.0, At::C => x - w / 2.0, At::R => x - w + 6.0 }; let c = self.c(); c.set_alpha(0.86); c.set_fill(&self.tone(0.0)); c.begin(); c.round_rect(l, y - t.size * 0.72, w, t.size * 1.4, 6.0); c.fill(); c.set_alpha(1.0); self.text(s, x, y, t); }
    /// a small sign drawn with the same line: size across, around x, y
    pub fn sign(&self, n: &'static str, x: f64, y: f64, size: f64, a: f64) { let c = self.c(); let k = size / 24.0; c.save(); c.translate(x - size / 2.0, y - size / 2.0); c.scale(k, k); c.set_stroke(&self.tone(a)); c.set_line(1.5 / k.max(0.6) * k.min(1.4)); c.set_cap("round"); c.set_join("round"); let mut m = self.signs.borrow_mut(); c.stroke_path(m.entry(n).or_insert_with(|| Path2D::new(strokes(n)))); c.restore(); }
    /// words broken into at most two lines that fit
    pub fn wrap(&self, s: &str, max: f64, size: f64) -> Vec<String> { if self.wide(s, size) <= max { return vec![s.into()]; } let w: Vec<&str> = s.split(' ').collect(); (1..w.len()).map(|i| [w[..i].join(" "), w[i..].join(" ")]).min_by(|a, b| { let f = |q: &[String; 2]| self.wide(&q[0], size).max(self.wide(&q[1], size)); f(a).total_cmp(&f(b)) }).map(|q| q.to_vec()).unwrap_or_else(|| vec![s.into()]) }
    /// a machine from the world, standing on y with its middle at x. False until its picture is here
    pub fn thing(&self, name: &str, x: f64, y: f64, w: f64, a: f64) -> bool { let i = self.dark as usize; let (Some(art), Some(n)) = (&self.art, crate::ui::thumb_at(name)) else { return false }; if !self.ready[i].get() { return false; } let c = self.c(); let h = w * 60.0 / 84.0; c.set_alpha(sat(a)); c.draw_image(&art[i], (n % 8) as f64 * 168.0, (n / 8) as f64 * 120.0, 168.0, 120.0, x - w / 2.0, y - h, w, h); c.set_alpha(1.0); true }
}
