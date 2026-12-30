//! Draws the world: land from the maps, everything on it from the inked sheets, then light, paper and glass over all.
use crate::json::Json;
use crate::spr::{self, NAMES};
use crate::util::*;
use crate::web::*;
use crate::world::*;
use std::{cell::RefCell, collections::HashMap, rc::Rc};
use wasm_bindgen::prelude::*;

mod c {
    pub const FRAG: u32 = 0x8B30; pub const VERT: u32 = 0x8B31; pub const T2: u32 = 0x0DE1; pub const T2A: u32 = 0x8C1A; pub const UNIT: u32 = 0x84C0; pub const MIN: u32 = 0x2801; pub const MAG: u32 = 0x2800; pub const WRAP_S: u32 = 0x2802; pub const WRAP_T: u32 = 0x2803; pub const NEAREST: i32 = 0x2600; pub const LINEAR: i32 = 0x2601; pub const MIP: i32 = 0x2703; pub const REPEAT: i32 = 0x2901; pub const CLAMP: i32 = 0x812F;
    pub const RGBA: u32 = 0x1908; pub const RGBA8: u32 = 0x8058; pub const RED: u32 = 0x1903; pub const R8: u32 = 0x8229; pub const R16F: u32 = 0x822D; pub const RG: u32 = 0x8227; pub const RG8: u32 = 0x822B; pub const RGBA32F: u32 = 0x8814; pub const U8: u32 = 0x1401; pub const F32: u32 = 0x1406; pub const U32: u32 = 0x1405;
    pub const FB: u32 = 0x8D40; pub const READ_FB: u32 = 0x8CA8; pub const RB: u32 = 0x8D41; pub const COLOR0: u32 = 0x8CE0; pub const DEPTH_AT: u32 = 0x8D00; pub const DEPTH24: u32 = 0x81A6; pub const BLEND: u32 = 0x0BE2; pub const DEPTH: u32 = 0x0B71; pub const ONE: u32 = 1; pub const INV_A: u32 = 0x0303; pub const FUNC_ADD: u32 = 0x8006; pub const MAX: u32 = 0x8008; pub const LEQUAL: u32 = 0x0203; pub const COLOR_BIT: u32 = 0x4000; pub const DEPTH_BIT: u32 = 0x100; pub const ARRAY: u32 = 0x8892; pub const ELEMENTS: u32 = 0x8893; pub const STATIC: u32 = 0x88E4; pub const STREAM: u32 = 0x88E0; pub const TRI: u32 = 4; pub const STRIP: u32 = 5; pub const ALIGN: u32 = 0x0CF5; pub const COLORSPACE: u32 = 0x9243;
}
const NONE: JsValue = JsValue::NULL;
const HEAD: &str = include_str!("shaders/head.glsl");
pub const INDEX: &str = include_str!("../web/art/index.json");
/// tiles the maps hold, and chunks along one side
const SPAN: i32 = 384;
const SLOTS: i32 = SPAN / CH;
const GRID: usize = 193;

pub struct Prog { p: JsValue, name: &'static str, parts: Vec<JsValue>, u: RefCell<HashMap<&'static str, JsValue>> }
impl Prog {
    /// only starts the work: the browser can then prepare all of them side by side
    fn new(gl: &Gl, name: &'static str, v: &str, f: &str) -> Prog {
        let p = gl.create_program(); let mut all = vec![]; for (k, s) in [(c::VERT, v), (c::FRAG, f)] { let h = gl.create_shader(k); gl.shader_source(&h, &format!("{HEAD}{s}")); gl.compile_shader(&h); gl.attach_shader(&p, &h); all.push(h); } gl.link_program(&p);
        Prog { p, name, parts: all, u: RefCell::default() }
    }
    fn check(&self, gl: &Gl) -> Result<(), String> {
        if gl.program_ok(&self.p, 0x8B82).is_truthy() { return Ok(()); } let mut t = format!("{}: {}", self.name, gl.program_log(&self.p).unwrap_or_default()); for h in &self.parts { if !gl.shader_ok(h, 0x8B81).is_truthy() { t += &gl.shader_log(h).unwrap_or_default(); } } Err(t)
    }
    fn at(&self, gl: &Gl, k: &'static str) -> JsValue { self.u.borrow_mut().entry(k).or_insert_with(|| gl.uniform_location(&self.p, k)).clone() }
    fn i(&self, gl: &Gl, k: &'static str, a: i32) { gl.uniform1i(&self.at(gl, k), a); }
    fn f(&self, gl: &Gl, k: &'static str, a: f64) { gl.uniform1f(&self.at(gl, k), a as f32); }
    fn f2(&self, gl: &Gl, k: &'static str, a: f64, b: f64) { gl.uniform2f(&self.at(gl, k), a as f32, b as f32); }
    fn f4(&self, gl: &Gl, k: &'static str, a: [f64; 4]) { gl.uniform4f(&self.at(gl, k), a[0] as f32, a[1] as f32, a[2] as f32, a[3] as f32); }
    fn v4(&self, gl: &Gl, k: &'static str, a: &[f32]) { gl.uniform4fv(&self.at(gl, k), a); }
}

/// what is known of one picture
#[derive(Clone, Debug, Default)]
pub struct Pic { pub w: f64, pub h: f64, pub px: f64, pub py: f64, pub s: f64, pub frames: usize, pub dirs: usize, pub foot: (f64, f64), pub first: usize, pub pages: Vec<usize>, pub marks: Vec<(String, f64, f64)> }
impl Pic { pub fn mark(&self, k: &str) -> Option<(f64, f64)> { self.marks.iter().find(|m| m.0 == k).map(|m| ((m.1 - self.px) / self.s, (m.2 - self.py) / self.s)) } /// its height above the ground point, in world px
    pub fn tall(&self) -> f64 { self.py / self.s } }

/// one thing to draw this frame
#[derive(Clone, Copy, Debug)]
pub struct Put { pub s: u16, pub frame: usize, pub x: f64, pub y: f64, pub z: f64, pub size: f64, pub flip: bool, pub seed: f64, pub foot: (f64, f64), pub bloom: f64, pub load: f64, pub broken: f64, pub plan: f64, pub busy: f64, pub lean: f64, pub squash: f64, pub anim: f64 }
impl Default for Put { fn default() -> Self { Put { s: 0, frame: 0, x: 0.0, y: 0.0, z: 0.0, size: 1.0, flip: false, seed: 0.3, foot: (1.0, 1.0), bloom: 1.0, load: 0.0, broken: 0.0, plan: 0.0, busy: 0.0, lean: 0.0, squash: 0.0, anim: 0.0 } } }

pub struct Panel { pub x: f64, pub y: f64, pub w: f64, pub h: f64, pub r: f64, pub alpha: f64, pub hover: f64 }

/// everything a frame needs, gathered by the game
#[derive(Default)]
pub struct Scene { pub puts: Vec<Put>, pub stage: Vec<Put>, pub lines: Vec<f32>, pub over: Vec<f32>, pub marks: Vec<f32>, pub under: Vec<f32>, pub rings: Vec<[f64; 4]>, pub pick: [f64; 4], pub veil: f64, pub from: (f64, f64), pub rain: f64, pub glass: Vec<Panel>, pub pointer: (f64, f64), pub arch: f64, pub sway: (f64, f64) }
impl Scene {
    pub fn clear(&mut self) { self.puts.clear(); self.stage.clear(); self.lines.clear(); self.over.clear(); self.marks.clear(); self.under.clear(); self.rings.clear(); self.glass.clear(); self.pick = [0.0; 4]; self.rain = 0.0; }
    /// a stretch of cable. style: 0 copper, 1 fibre, 2 under the sea, 3 through the air, 4 overhead wire
    pub fn line(&mut self, a: [f64; 3], b: [f64; 3], half: f64, style: f64, d0: f64, d1: f64, drawn: f64, load: f64) { let v = if style > 3.5 { &mut self.over } else { &mut self.lines }; v.extend([a[0], a[1], a[2], half, b[0], b[1], b[2], style, d0, d1, drawn, load].map(|q| q as f32)); }
    pub fn mark(&mut self, p: [f64; 3], size: f64, shape: f64, dir: (f64, f64), k: f64, seed: f64, age: f64) { let v = if shape > 12.5 { &mut self.under } else { &mut self.marks }; v.extend([p[0], p[1], p[2], size, shape, dir.0, dir.1, k, seed, age, 0.0, 0.0].map(|q| q as f32)); }
}

struct Target { t: JsValue, f: JsValue, d: JsValue, w: i32, h: i32 }
struct Buf { vao: JsValue, b: JsValue, n: i32 }
struct Held { at: (i32, i32), big: Buf, small: Buf, high: f64, wet: bool }
struct Group { t: JsValue, layers: i32, pages: Vec<usize>, asked: bool }

pub struct Render {
    pub gl: Gl, land: Prog, spr: Prog, line: Prog, mark: Prog, page: Prog, arch: Prog, copy: Prog, ground: Prog, blur: Prog, glass: Prog, full: JsValue, noise: JsValue, tab: JsValue, a: JsValue, b: JsValue, h: JsValue, seen: JsValue, rip: JsValue, g: JsValue, idx: JsValue, idx_n: i32, mesh: JsValue, dynb: Buf, lineb: Buf, markb: Buf,
    turn: u32, scene: Option<Target>, paper: Option<Target>, soft: [Option<Target>; 2], refl: Option<Target>, crop: JsValue, groups: Vec<Group>, sheets: Vec<(String, f64, f64, usize, i32)>, pub pics: Vec<Pic>, fade: Vec<f32>, come: Rc<RefCell<Vec<(usize, Bitmap)>>>, pub ready: usize, pub failed: Rc<RefCell<Vec<usize>>>, half: bool,
    held: HashMap<(i32, i32), Held>, slot: HashMap<(i32, i32), (i32, i32)>, pub cam: [f64; 3], pub view: (f64, f64), pub scale: f64, pub dark: f64, pub sun: f64, pub time: f64, pub wind: (f64, f64), pub gone: (f64, f64), pub low: f64, pub drawn: usize, pub short: usize, ground_in: bool, pub canvas: El, data: Vec<f32>, flat: (Vec<u8>, Vec<u8>, Vec<f32>), pub pond: (f64, f64, f64),
}

fn tex(gl: &Gl, kind: u32, min: i32, mag: i32, wrap: i32) -> JsValue { let t = gl.create_texture(); gl.bind_texture(kind, &t); gl.tex_parameteri(kind, c::MIN, min); gl.tex_parameteri(kind, c::MAG, mag); gl.tex_parameteri(kind, c::WRAP_S, wrap); gl.tex_parameteri(kind, c::WRAP_T, wrap); t }
fn attribs(gl: &Gl, n: u32) -> Buf { let (vao, b) = (gl.create_vertex_array(), gl.create_buffer()); gl.bind_vertex_array(&vao); gl.bind_buffer(c::ARRAY, &b); for i in 0..n { gl.enable_attrib(i); gl.attrib_pointer(i, 4, c::F32, false, n as i32 * 16, i as i32 * 16); gl.attrib_divisor(i, 1); } gl.bind_vertex_array(&NONE); Buf { vao, b, n: 0 } }
fn levels(w: i32, h: i32) -> i32 { 32 - (w.max(h) as u32).leading_zeros() as i32 }

impl Render {
    pub fn new(canvas: El) -> Result<Render, String> {
        let ctx = canvas.context("webgl2", &js_parse(r#"{"alpha":false,"antialias":false,"depth":false,"stencil":false,"powerPreference":"high-performance","preserveDrawingBuffer":false}"#)); if ctx.is_null() || ctx.is_undefined() { return Err("This world needs WebGL 2, which this browser does not offer.".into()); } let gl: Gl = ctx.unchecked_into(); gl.pixel_storei(c::ALIGN, 1); gl.pixel_storei(c::COLORSPACE, 0);
        let full = include_str!("shaders/full.vert"); let p = |n, v, f| Prog::new(&gl, n, v, f); let (land, sprp, line, mark) = (p("land", include_str!("shaders/land.vert"), include_str!("shaders/land.frag")), p("sprite", include_str!("shaders/spr.vert"), include_str!("shaders/spr.frag")), p("line", include_str!("shaders/line.vert"), include_str!("shaders/line.frag")), p("mark", include_str!("shaders/mark.vert"), include_str!("shaders/mark.frag")));
        let (page, arch, copy, ground, blur, glass) = (p("page", full, include_str!("shaders/page.frag")), p("arch", full, include_str!("shaders/arch.frag")), p("copy", full, include_str!("shaders/copy.frag")), p("ground", full, include_str!("shaders/ground.frag")), p("blur", full, include_str!("shaders/blur.frag")), p("glass", include_str!("shaders/glass.vert"), include_str!("shaders/glass.frag")));
        // two layers of even noise, the grain behind every brush edge
        let mut r = Rng::new(91); let px: Vec<u8> = (0..256 * 256 * 2).map(|_| (r.next() * 255.99) as u8).collect(); let noise = tex(&gl, c::T2, c::MIP, c::LINEAR, c::REPEAT); gl.tex_storage_2d(c::T2, 9, c::RG8, 256, 256); gl.tex_sub_u8(c::T2, 0, 0, 0, 256, 256, c::RG, c::U8, &px); gl.generate_mipmap(c::T2);
        // the index of pictures
        let j = Json::parse(INDEX).map_err(|_| "The picture index is broken.")?; let half = memory() < 4.0 || (touch() && size().0.min(size().1) < 700.0) || option("half").is_some(); let mut groups: Vec<Group> = (0..5).map(|_| Group { t: NONE, layers: 0, pages: vec![], asked: false }).collect(); let mut sheets = vec![];
        for (i, s) in j.get("sheets").arr().iter().enumerate() { let f = s.get("file").str().to_string(); let g = match f.trim_end_matches(".webp").trim_end_matches(|q: char| q.is_ascii_digit()) { "start" | "town" | "nature" => 0, "people" => 1, "wonders" | "city" => 2, "machines" => 3, _ => 4 }; let layer = groups[g].layers; groups[g].layers += 1; groups[g].pages.push(i); sheets.push((f, s.get("w").num(), s.get("h").num(), g, layer)); }
        let mut pics = vec![Pic::default(); NAMES.len()]; let mut rows: Vec<f32> = vec![]; for (i, n) in NAMES.iter().enumerate() { let s = j.get("sprites").get(n); if !s.has("w") { continue; } let foot = s.get("foot").arr(); let mut q = Pic { w: s.get("w").num(), h: s.get("h").num(), px: s.get("px").num(), py: s.get("py").num(), s: s.get("s").num(), frames: s.get("frames").num_or(1.0) as usize, dirs: s.get("dirs").num_or(1.0) as usize, foot: (foot.first().map_or(1.0, |f| f.num()), foot.get(1).map_or(1.0, |f| f.num())), first: rows.len() / 8, pages: vec![], marks: s.get("marks").arr().iter().map(|m| { let m = m.arr(); (m[0].str().to_string(), m[1].num(), m[2].num()) }).collect() };
            for a in s.get("at").arr() { let a: Vec<f64> = a.arr().iter().map(|v| v.num()).collect(); let sh = &sheets[a[0] as usize]; if !q.pages.contains(&(a[0] as usize)) { q.pages.push(a[0] as usize); } rows.extend([a[1], a[2], q.w, q.h, q.px, q.py, q.s, (sh.3 * 16) as f64 + sh.4 as f64].map(|v| v as f32)); } pics[i] = q; }
        let th = (rows.len() / 4).div_ceil(512).max(1); rows.resize(th * 512 * 4, 0.0); let tab = tex(&gl, c::T2, c::NEAREST, c::NEAREST, c::CLAMP); gl.tex_storage_2d(c::T2, 1, c::RGBA32F, 512, th as i32); gl.tex_sub_f32(c::T2, 0, 0, 0, 512, th as i32, c::RGBA, c::F32, &rows);
        let map = |f: u32, w: i32, min: i32| { let t = tex(&gl, c::T2, min, c::LINEAR, c::REPEAT); gl.tex_storage_2d(c::T2, 1, f, w, w); t }; let m = SPAN * RES as i32; let (a, b, h, seen) = (map(c::RGBA8, m, c::LINEAR), map(c::RGBA8, m, c::LINEAR), map(c::R16F, m, c::LINEAR), map(c::R8, SPAN, c::LINEAR)); let rip = tex(&gl, c::T2, c::LINEAR, c::LINEAR, c::CLAMP); gl.tex_storage_2d(c::T2, 1, c::R16F, crate::physics::POND as i32, crate::physics::POND as i32);
        let g = tex(&gl, c::T2A, c::MIP, c::LINEAR, c::REPEAT); gl.tex_storage_3d(c::T2A, 10, c::RGBA8, 512, 512, 8);
        let mut ix: Vec<u32> = Vec::with_capacity((GRID - 1) * (GRID - 1) * 6); for y in 0..GRID as u32 - 1 { for x in 0..GRID as u32 - 1 { let k = y * GRID as u32 + x; let n = k + GRID as u32; ix.extend([k, n, k + 1, k + 1, n, n + 1]); } } let mesh = gl.create_vertex_array(); gl.bind_vertex_array(&mesh); let idx = gl.create_buffer(); gl.bind_buffer(c::ELEMENTS, &idx); gl.buffer_u32(c::ELEMENTS, &ix, c::STATIC); let empty = gl.create_vertex_array(); gl.bind_vertex_array(&NONE); let (dynb, lineb, markb) = (attribs(&gl, 4), attribs(&gl, 3), attribs(&gl, 3)); let crop = gl.create_framebuffer(); let n = N * N; let mut fa = vec![0u8; n * 4]; for q in 0..n { fa[q * 4] = 40; fa[q * 4 + 1] = 0; } let fade = vec![0.0; 80];
        for q in [&land, &sprp, &line, &mark, &page, &arch, &copy, &ground, &blur, &glass] { q.check(&gl)?; }
        Ok(Render { turn: 0, land, spr: sprp, line, mark, page, arch, copy, ground, blur, glass, full: empty, noise, tab, a, b, h, seen, rip, g, idx, idx_n: ix.len() as i32, mesh, dynb, lineb, markb, scene: None, paper: None, soft: [None, None], refl: None, crop, groups, sheets, pics, fade, come: Rc::default(), ready: 0, failed: Rc::default(), half, held: HashMap::new(), slot: HashMap::new(), cam: [0.0, 0.0, 1.0], view: (1.0, 1.0), scale: 1.0, dark: 0.0, sun: 0.0, time: 0.0, wind: (0.3, 0.1), gone: (0.0, 0.0), low: 0.1, drawn: 0, short: 0, ground_in: false, canvas, data: vec![], flat: (fa, vec![0; n * 4], vec![0.0; n]), pond: (0.0, 0.0, 1.0), gl })
    }

    // ---- pictures arrive one at a time, the ones that are needed first
    pub fn ask(&mut self, group: usize) { if self.groups[group].asked { return; } self.groups[group].asked = true; let v = crate::util::hash(INDEX); if group == 0 { self.fetch(999, format!("art/ground.webp?v={v:x}")); } let l: Vec<(usize, String)> = self.groups[group].pages.iter().map(|&p| (p, format!("art/{}?v={v:x}", self.sheets[p].0))).collect(); for (p, u) in l { self.fetch(p, u); } }
    fn fetch(&self, p: usize, u: String) { let (q, bad) = (self.come.clone(), self.failed.clone()); picture(&u, self.half && p != 999).then(&call(move |b| q.borrow_mut().push((p, b.unchecked_into()))), &call(move |_| bad.borrow_mut().push(p))); }
    pub fn loaded(&self, group: usize) -> bool { let g = &self.groups[group]; g.asked && g.pages.iter().all(|p| self.fade[self.code(*p)] > 0.0) }
    fn code(&self, p: usize) -> usize { self.sheets[p].3 * 16 + self.sheets[p].4 as usize }
    pub fn part(&self, group: usize) -> f64 { let g = &self.groups[group]; g.pages.iter().filter(|p| self.fade[self.code(**p)] > 0.0).count() as f64 / g.pages.len().max(1) as f64 }
    pub fn has(&self, s: u16) -> bool { let p = &self.pics[s as usize]; !p.pages.is_empty() && p.pages.iter().all(|p| self.fade[self.code(*p)] > 0.0) }
    fn take(&mut self) {
        self.turn = self.turn.wrapping_add(1); if self.turn & 1 == 0 || self.come.borrow().is_empty() { return; } let (p, img) = self.come.borrow_mut().remove(0); let gl = self.gl.clone(); gl.active_texture(c::UNIT); let t = tex(&gl, c::T2, if p == 999 { c::LINEAR } else { c::MIP }, c::LINEAR, c::CLAMP); gl.tex_image_from(c::T2, 0, c::RGBA8, c::RGBA, c::U8, &img); if p != 999 { gl.generate_mipmap(c::T2); } let _ = img.close(); gl.disable(c::BLEND); gl.disable(c::DEPTH); gl.bind_vertex_array(&self.full); gl.bind_framebuffer(c::FB, &self.crop); gl.active_texture(c::UNIT); self.ready += 1;
        if p == 999 { gl.bind_texture(c::T2, &t); gl.use_program(&self.ground.p); self.ground.i(&gl, "uTex", 0); gl.viewport(0, 0, 512, 512); for l in 0..8 { gl.framebuffer_texture_layer(c::FB, c::COLOR0, &self.g, 0, l); self.ground.f(&gl, "uLayer", l as f64); gl.draw_arrays(c::TRI, 0, 3); } gl.bind_texture(c::T2A, &self.g); gl.generate_mipmap(c::T2A); self.ground_in = true; }
        else { let (_, w, h, g, layer) = self.sheets[p].clone(); let z = if self.half { 1024 } else { 2048 }; if self.groups[g].t.is_null() { let a = tex(&gl, c::T2A, c::MIP, c::LINEAR, c::CLAMP); gl.tex_storage_3d(c::T2A, if g == 4 { 5 } else { 6 }, c::RGBA8, z, z, self.groups[g].layers); self.groups[g].t = a; } gl.bind_texture(c::T2, &t); gl.use_program(&self.copy.p); self.copy.i(&gl, "uTex", 0); self.copy.f4(&gl, "uCrop", [2048.0 / w, 2048.0 / h, 0.0, 0.0]); for l in 0..if g == 4 { 5 } else { 6 } { gl.viewport(0, 0, z >> l, z >> l); gl.framebuffer_texture_layer(c::FB, c::COLOR0, &self.groups[g].t, l, layer); gl.draw_arrays(c::TRI, 0, 3); } let k = self.code(p); self.fade[k] = 0.01; }
        gl.bind_framebuffer(c::FB, &NONE); gl.delete_texture(&t);
    }

    // ---- the maps follow the view
    pub fn screen(&self, x: f64, y: f64, z: f64) -> (f64, f64) { let (px, py) = to_px(x, y); ((px - self.cam[0]) * self.cam[2] + self.view.0 / 2.0, (py - z * 78.384 - self.cam[1]) * self.cam[2] + self.view.1 / 2.0) }
    pub fn flat(&self, sx: f64, sy: f64) -> (f64, f64) { ((sx - self.view.0 / 2.0) / self.cam[2] + self.cam[0], (sy - self.view.1 / 2.0) / self.cam[2] + self.cam[1]) }
    /// the point of ground under the pointer, hills and all: the nearest slope that covers it
    pub fn ground(&self, w: &World, sx: f64, sy: f64) -> (f64, f64) { let (px, py) = self.flat(sx, sy); let mut z = 14.0; while z > 0.0 { let (x, y) = to_tile(px, py + z * 78.384); if w.known(x, y).is_some_and(|c| c.height(x, y) >= z) { return (x, y); } z -= 0.12; } to_tile(px, py) }
    /// the smallest zoom that the maps can still cover
    pub fn min_zoom(&self) -> f64 { ((self.view.0 / 64.0 + self.view.1 / 32.0) / 2.0 / 330.0).max(self.low) }
    fn sees(&self, cx: i32, cy: i32, high: f64, m: f64) -> bool { let (x, y, s) = ((cx * CH) as f64, (cy * CH) as f64, CH as f64); let (l, _) = self.screen(x, y + s, 0.0); let (r, _) = self.screen(x + s, y, 0.0); let (_, t) = self.screen(x, y, high + 3.5); let (_, b) = self.screen(x + s, y + s, 0.0); r > -m && l < self.view.0 + m && b > -m && t < self.view.1 + m }
    pub fn sync(&mut self, w: &mut World, budget: f64) {
        let gl = self.gl.clone(); let t0 = now(); let (cx, cy) = to_tile(self.cam[0], self.cam[1]); let (cx, cy) = chunk_of(cx, cy);
        for k in w.stale.drain(..) { if let Some(h) = self.held.get_mut(&k) { h.at = (i32::MAX, 0); } } let fresh: Vec<_> = w.fresh.drain().collect(); for k in fresh { if self.held.contains_key(&k) { self.put_seen(w, k); } }
        let r = SLOTS / 2; let mut want: Vec<(i32, (i32, i32))> = vec![]; for j in -r..r { for i in -r..r { let k = (cx + i, cy + j); let have = self.held.get(&k).map(|h| h.at == k).unwrap_or(false); if have { continue; } let see = self.sees(k.0, k.1, 6.0, 0.0); if see && !self.held.contains_key(&k) { self.blank(k); } let near = self.sees(k.0, k.1, 9.0, 260.0); want.push((i * i + j * j + if see { 0 } else if near { 500 } else { 4000 }, k)); } } want.sort(); self.short = want.iter().take_while(|q| q.0 < 500).count();
        let idle = want.first().is_none_or(|q| q.0 >= 500); let lim = if idle { budget * 0.4 } else { budget }; for (d, k) in want { if d >= 4000 && (self.turn % 3 != 0 || now() - t0 > 0.5) { break; } self.put_chunk(w, k); if now() - t0 > lim { break; } } gl.bind_texture(c::T2, &NONE);
    }
    fn at(k: (i32, i32)) -> ((i32, i32), i32, i32) { let s = (k.0.rem_euclid(SLOTS), k.1.rem_euclid(SLOTS)); (s, s.0 * N as i32, s.1 * N as i32) }
    fn blank(&mut self, k: (i32, i32)) { let (s, x, y) = Self::at(k); let gl = self.gl.clone(); if self.slot.get(&s) == Some(&(i32::MAX, 0)) { return; } if let Some(o) = self.slot.insert(s, (i32::MAX, 0)) { self.drop_chunk(o); } let n = N as i32; gl.active_texture(c::UNIT); gl.bind_texture(c::T2, &self.a); gl.tex_sub_u8(c::T2, 0, x, y, n, n, c::RGBA, c::U8, &self.flat.0); gl.bind_texture(c::T2, &self.b); gl.tex_sub_u8(c::T2, 0, x, y, n, n, c::RGBA, c::U8, &self.flat.1); gl.bind_texture(c::T2, &self.h); gl.tex_sub_f32(c::T2, 0, x, y, n, n, c::RED, c::F32, &self.flat.2); gl.bind_texture(c::T2, &self.seen); gl.tex_sub_u8(c::T2, 0, s.0 * CH, s.1 * CH, CH, CH, c::RED, c::U8, &[0; 256]); }
    fn drop_chunk(&mut self, k: (i32, i32)) { if let Some(h) = self.held.remove(&k) { for b in [h.big, h.small] { self.gl.delete_vertex_array(&b.vao); self.gl.delete_buffer(&b.b); } } }
    fn put_seen(&self, w: &World, k: (i32, i32)) { let (s, _, _) = Self::at(k); let z = [0u8; 256]; let v: &[u8] = w.seen.get(&k).map(|b| &b[..]).unwrap_or(&z); self.gl.active_texture(c::UNIT); self.gl.bind_texture(c::T2, &self.seen); self.gl.tex_sub_u8(c::T2, 0, s.0 * CH, s.1 * CH, CH, CH, c::RED, c::U8, v); }
    fn put_chunk(&mut self, w: &mut World, k: (i32, i32)) {
        let ch = w.chunk(k.0, k.1); let (s, x, y) = Self::at(k); let gl = self.gl.clone(); if let Some(o) = self.slot.insert(s, k) { if o != k { self.drop_chunk(o); } } self.drop_chunk(k); let n = N as i32; gl.active_texture(c::UNIT); gl.bind_texture(c::T2, &self.a); gl.tex_sub_u8(c::T2, 0, x, y, n, n, c::RGBA, c::U8, &ch.a); gl.bind_texture(c::T2, &self.b); gl.tex_sub_u8(c::T2, 0, x, y, n, n, c::RGBA, c::U8, &ch.b); gl.bind_texture(c::T2, &self.h); gl.tex_sub_f32(c::T2, 0, x, y, n, n, c::RED, c::F32, &ch.h); self.put_seen(w, k);
        let mut v = [vec![], vec![]]; for t in &ch.things { let p = Put { s: t.s, frame: t.dir as usize * self.pics[t.s as usize].frames, x: t.x, y: t.y, z: t.z, size: t.size, flip: t.flip, seed: t.seed, foot: (t.foot.0 as f64, t.foot.1 as f64), bloom: 2.0, ..Default::default() }; let l = &mut v[t.small() as usize]; self.push(l, &p); if let Some((s, fps, up)) = Self::hub(t.s) { let q = Put { s, frame: 0, anim: fps, x: t.x + 0.3, y: t.y + 0.3, z: t.z + up * t.size + 0.245, foot: (0.0, 0.0), ..p }; self.push(&mut v[0], &q); } }
        let mk = |v: &Vec<f32>| { let mut b = attribs(&gl, 4); gl.bind_buffer(c::ARRAY, &b.b); gl.buffer_f32(c::ARRAY, v, c::STATIC); b.n = v.len() as i32 / 16; b }; let (big, small) = (mk(&v[0]), mk(&v[1])); let high = ch.h.iter().cloned().fold(0.0f32, f32::max) as f64; let wet = ch.a.chunks(4).any(|p| p[0] > 128); self.held.insert(k, Held { at: k, big, small, high, wet });
    }
    /// what turns on top of a tower, how fast, and how high up
    fn hub(s: u16) -> Option<(u16, f64, f64)> { match s { spr::WINDMILL => Some((spr::SAILS, 5.0, 1.98)), spr::TURBINE => Some((spr::ROTOR, 9.0, 3.46)), _ => None } }
    /// the land is another land now: take everything off the maps
    pub fn forget(&mut self) { let l: Vec<_> = self.held.keys().copied().collect(); for k in l { self.blank(k); } }
    fn push(&self, v: &mut Vec<f32>, p: &Put) { let q = &self.pics[p.s as usize]; if q.w == 0.0 { return; } let n = if p.anim > 0.0 { q.frames as f64 } else { 1.0 }; v.extend([p.x, p.y, p.z, if p.flip { -p.size } else { p.size }, (q.first + p.frame.min(q.frames * q.dirs - 1)) as f64, p.anim.floor() * 64.0 + n, p.seed, p.foot.0 + 16.0 * p.foot.1, p.bloom, p.load, p.broken, p.plan, p.busy, spr::sway(p.s) as f64, p.lean, p.squash].map(|f| f as f32)); }
    pub fn ripples(&mut self, p: &mut crate::physics::Pond) { self.pond = (p.ox as f64, p.oy as f64, crate::physics::POND as f64 / crate::physics::PR); if p.live < 1e-4 { return; } let n = crate::physics::POND as i32; self.gl.active_texture(c::UNIT); self.gl.bind_texture(c::T2, &self.rip); self.gl.tex_sub_f32(c::T2, 0, 0, 0, n, n, c::RED, c::F32, &p.h); }

    // ---- a frame
    fn target(&self, old: Option<Target>, w: i32, h: i32, mips: bool, depth: bool) -> Option<Target> {
        if let Some(t) = &old { if t.w == w && t.h == h { return old; } self.gl.delete_texture(&t.t); } let gl = &self.gl; gl.active_texture(c::UNIT); let t = tex(gl, c::T2, if mips { c::MIP } else { c::LINEAR }, c::LINEAR, c::CLAMP); gl.tex_storage_2d(c::T2, if mips { levels(w, h).min(8) } else { 1 }, c::RGBA8, w, h); let f = gl.create_framebuffer(); gl.bind_framebuffer(c::FB, &f); gl.framebuffer_texture_2d(c::FB, c::COLOR0, c::T2, &t, 0); let d = if depth { let d = gl.create_renderbuffer(); gl.bind_renderbuffer(c::RB, &d); gl.renderbuffer_storage(c::RB, c::DEPTH24, w, h); gl.framebuffer_renderbuffer(c::FB, c::DEPTH_AT, c::RB, &d); d } else { NONE }; Some(Target { t, f, d, w, h })
    }
    pub fn resize(&mut self) {
        let (w, h) = size(); let k = dpr().min(2.0) * self.scale; let (pw, ph) = (((w * k) as i32).max(8), ((h * k) as i32).max(8)); self.view = (w, h); if self.scene.as_ref().is_some_and(|s| s.w == pw && s.h == ph) { return; } for t in [&self.scene, &self.refl].into_iter().flatten() { if !t.d.is_null() { self.gl.bind_renderbuffer(c::RB, &NONE); } } self.canvas.set_width(pw as u32); self.canvas.set_height(ph as u32);
        let o = self.scene.take(); self.scene = self.target(o, pw, ph, true, true); let o = self.paper.take(); self.paper = self.target(o, pw, ph, false, false); let o = self.refl.take(); self.refl = self.target(o, (pw / 2).max(4), (ph / 2).max(4), false, true); for i in 0..2 { let o = self.soft[i].take(); self.soft[i] = self.target(o, (pw / 4).max(2), (ph / 4).max(2), false, false); }
    }
    fn bind(&self, u: u32, k: u32, t: &JsValue) { self.gl.active_texture(c::UNIT + u); self.gl.bind_texture(k, t); }
    fn common(&self, p: &Prog) { let gl = &self.gl; gl.use_program(&p.p); gl.uniform3f(&p.at(gl, "uCam"), self.cam[0] as f32, self.cam[1] as f32, self.cam[2] as f32); p.f2(gl, "uView", self.view.0, self.view.1); p.f(gl, "uTime", self.time); p.f(gl, "uDark", self.dark); p.f(gl, "uSun", self.sun); p.f(gl, "uDpr", self.scene.as_ref().map_or(1.0, |s| s.w as f64 / self.view.0)); p.f2(gl, "uWind", self.wind.0, self.wind.1); p.f2(gl, "uGone", self.gone.0, self.gone.1); p.i(gl, "uNoise", 0); self.bind(0, c::T2, &self.noise); }
    fn sprites(&self, pass: i32, flip: f64, stage: f64, zoom: Option<f64>) { let (gl, p) = (&self.gl, &self.spr); self.common(p); if let Some(z) = zoom { gl.uniform3f(&p.at(gl, "uCam"), 0.0, 0.0, z as f32); } p.i(gl, "uTab", 1); self.bind(1, c::T2, &self.tab); p.i(gl, "uSeen", 2); self.bind(2, c::T2, &self.seen); for (i, k) in ["uP0", "uP1", "uP2", "uP3", "uP4"].into_iter().enumerate() { p.i(gl, k, 3 + i as i32); self.bind(3 + i as u32, c::T2A, &self.groups[i].t); } p.v4(gl, "uFade", &self.fade); p.f(gl, "uLod", if self.half { 1.0 } else { 0.0 }); p.f(gl, "uFlip", flip); p.f(gl, "uStage", stage); p.i(gl, "uPass", pass); }
    fn draw(&self, b: &Buf, n: i32) { if n > 0 { self.gl.bind_vertex_array(&b.vao); self.gl.draw_arrays_instanced(c::STRIP, 0, 4, n); } }
    fn fill(&self, b: &Buf, v: &[f32], w: i32) -> i32 { if v.is_empty() { return 0; } self.gl.bind_buffer(c::ARRAY, &b.b); self.gl.buffer_f32(c::ARRAY, v, c::STREAM); v.len() as i32 / w }

    pub fn frame(&mut self, s: &mut Scene, dt: f64) {
        self.take(); for f in &mut self.fade { if *f > 0.0 { *f = (*f + dt as f32 * 1.4).min(1.0); } } self.resize(); let gl = self.gl.clone(); let z = self.cam[2]; let (vw, vh) = self.view;
        let mut near: Vec<(i32, &Held)> = self.held.iter().filter(|(k, h)| self.sees(k.0, k.1, h.high, 40.0)).map(|(k, h)| (k.0 + k.1, h)).collect(); near.sort_by_key(|q| q.0); let high = near.iter().map(|q| q.1.high).fold(0.0, f64::max); let wet = near.iter().any(|q| q.1.wet) && z > 0.25; let little = z > 0.2;
        s.puts.sort_by(|a, b| (a.x + a.y).total_cmp(&(b.x + b.y))); let mut data = std::mem::take(&mut self.data); data.clear(); for p in &s.puts { self.push(&mut data, p); } let nd = self.fill(&self.dynb, &data, 16); self.drawn = nd as usize + near.iter().map(|q| q.1.big.n + if little { q.1.small.n } else { 0 }).sum::<i32>() as usize; let scene = self.scene.as_ref().unwrap();
        if s.veil < 0.999 && s.arch < 0.999 {
            gl.clear_color(0.0, 0.0, 0.0, 0.0); gl.depth_func(c::LEQUAL); gl.blend_equation(c::FUNC_ADD); gl.blend_func(c::ONE, c::INV_A);
            if wet { let r = self.refl.as_ref().unwrap(); gl.bind_framebuffer(c::FB, &r.f); gl.viewport(0, 0, r.w, r.h); gl.depth_mask(true); gl.clear(c::COLOR_BIT | c::DEPTH_BIT); gl.enable(c::DEPTH); gl.enable(c::BLEND); self.sprites(2, -1.0, 0.0, None); for (_, h) in &near { self.draw(&h.big, h.big.n); } self.draw(&self.dynb, nd); }
            gl.bind_framebuffer(c::FB, &scene.f); gl.viewport(0, 0, scene.w, scene.h); gl.depth_mask(true); gl.clear(c::COLOR_BIT | c::DEPTH_BIT); gl.enable(c::DEPTH); gl.disable(c::BLEND);
            // the land: a net of points over what is in view, lifted by the height map
            let p = &self.land; self.common(p); for (i, (k, kind, t)) in [("uA", c::T2, &self.a), ("uB", c::T2, &self.b), ("uH", c::T2, &self.h), ("uSeen", c::T2, &self.seen), ("uRip", c::T2, &self.rip), ("uG", c::T2A, &self.g)].into_iter().enumerate() { p.i(&gl, k, i as i32 + 1); self.bind(i as u32 + 1, kind, t); } let blank = NONE; p.i(&gl, "uRef", 7); self.bind(7, c::T2, if wet { &self.refl.as_ref().unwrap().t } else { &blank }); p.f(&gl, "uMirror", if wet { 1.0 } else { 0.0 }); p.f(&gl, "uHigh", if z > 0.16 { high } else { 0.0 }); p.f4(&gl, "uPick", s.pick); p.f4(&gl, "uPond", [self.pond.0, self.pond.1, self.pond.2, 0.0]); let mut r: Vec<f32> = s.rings.iter().take(8).flat_map(|q| q.map(|v| v as f32)).collect(); p.i(&gl, "uRings", r.len() as i32 / 4); r.resize(32, 0.0); p.v4(&gl, "uRing", &r);
            let c0 = [self.flat(0.0, 0.0), self.flat(vw, 0.0), self.flat(0.0, vh), self.flat(vw, vh)]; let (mut x0, mut x1, mut y0, mut y1) = (f64::MAX, f64::MIN, f64::MAX, f64::MIN); for (i, (px, py)) in c0.into_iter().enumerate() { for up in [0.0, if i > 1 { high * 78.4 } else { 0.0 }] { let (x, y) = to_tile(px, py + up); x0 = x0.min(x); x1 = x1.max(x); y0 = y0.min(y); y1 = y1.max(y); } } let span = (x1 - x0).max(y1 - y0) + 2.0; let mut step = 0.25; while step * (GRID as f64 - 2.0) < span { step *= 2.0; } let q = |v: f64| ((v - 1.0) / step).floor() * step; p.f4(&gl, "uGrid", [q(x0), q(y0), step, GRID as f64]); gl.bind_vertex_array(&self.mesh); gl.draw_elements(c::TRI, self.idx_n, c::U32, 0);
            gl.enable(c::BLEND); gl.depth_mask(false); let marks = |v: &[f32]| { if !v.is_empty() { self.common(&self.mark); let n = self.fill(&self.markb, v, 12); self.draw(&self.markb, n); } }; let lines = |v: &[f32]| { if !v.is_empty() { self.common(&self.line); self.line.f(&gl, "uFlip", 1.0); let n = self.fill(&self.lineb, v, 12); self.draw(&self.lineb, n); } };
            gl.blend_equation(c::MAX); marks(&s.under.chunks(12).filter(|m| !(13.5..14.5).contains(&m[4])).flatten().copied().collect::<Vec<_>>()); self.sprites(1, 1.0, 0.0, None); for (_, h) in &near { self.draw(&h.big, h.big.n); if little && z > 0.4 { self.draw(&h.small, h.small.n); } } self.draw(&self.dynb, nd); gl.blend_equation(c::FUNC_ADD); marks(&s.under.chunks(12).filter(|m| (13.5..14.5).contains(&m[4])).flatten().copied().collect::<Vec<_>>());
            lines(&s.lines); let soft = z > 0.45; for pass in if soft { &[4, 3][..] } else { &[0][..] } { gl.depth_mask(*pass != 3); self.sprites(*pass, 1.0, 0.0, None); for (_, h) in &near { self.draw(&h.big, h.big.n); if little { self.draw(&h.small, h.small.n); } } self.draw(&self.dynb, nd); } gl.depth_mask(false); lines(&s.over); marks(&s.marks); gl.depth_mask(true);
        } else { gl.bind_framebuffer(c::FB, &scene.f); gl.viewport(0, 0, scene.w, scene.h); gl.clear_color(0.968, 0.0, 0.0, 0.0); gl.clear(c::COLOR_BIT); }
        // night light, paper, rain, the veil that clears the page
        gl.disable(c::DEPTH); gl.disable(c::BLEND); self.bind(1, c::T2, &scene.t); gl.generate_mipmap(c::T2); let paper = self.paper.as_ref().unwrap(); gl.bind_framebuffer(c::FB, &paper.f); gl.viewport(0, 0, paper.w, paper.h); gl.bind_vertex_array(&self.full); let p = &self.page; self.common(p); p.i(&gl, "uTex", 1); self.bind(1, c::T2, &scene.t); p.f(&gl, "uVeil", s.veil); p.f(&gl, "uRain", s.rain); p.f2(&gl, "uFrom", s.from.0, s.from.1); gl.draw_arrays(c::TRI, 0, 3);
        gl.enable(c::BLEND); gl.blend_func(c::ONE, c::INV_A);
        let (na, st) = (spr::ARCH_NEAR as usize, spr::ARCH_STREET as usize); if s.arch > 0.0 && self.groups[4].pages.len() > 1 && !self.groups[4].t.is_null() && self.pics[na].w > 0.0 { // the opening: walk through the arch and out into the world
            let p = &self.arch; self.common(p); p.i(&gl, "uP", 1); self.bind(1, c::T2A, &self.groups[4].t); let o = 1.0 - s.arch; let e = o * o * (3.0 - 2.0 * o); let lay = |i: usize| self.sheets[self.pics[i].pages[0]].4 as f64; p.f4(&gl, "uNear", [1.02 + e * 3.4, s.sway.0 * 0.010, -0.02 * e + s.sway.1 * 0.006, lay(na)]); p.f4(&gl, "uStreet", [1.03 + e * 0.75, s.sway.0 * 0.0035, s.sway.1 * 0.002, lay(st)]); p.f(&gl, "uOpen", o); p.f(&gl, "uReady", self.fade[self.code(self.pics[na].pages[0])].min(self.fade[self.code(self.pics[st].pages[0])]) as f64); gl.draw_arrays(c::TRI, 0, 3); }
        if !s.stage.is_empty() { for p in &s.stage { data.clear(); let mut q = *p; q.size = 1.0; self.push(&mut data, &q); let n = self.fill(&self.dynb, &data, 16); for pass in [1, 0] { self.sprites(pass, 1.0, 1.0, Some(p.size)); self.draw(&self.dynb, n); } } } self.data = data;
        if !s.glass.is_empty() { // panels bend what lies behind them, sharp at the rim and frosted in the middle
            gl.disable(c::BLEND); gl.bind_vertex_array(&self.full); let b = &self.blur; gl.use_program(&b.p); b.i(&gl, "uTex", 1); let (q0, q1) = (self.soft[0].as_ref().unwrap(), self.soft[1].as_ref().unwrap()); gl.viewport(0, 0, q0.w, q0.h); for (from, to, dx, dy) in [(paper, q0, 1.4, 0.0), (q0, q1, 0.0, 1.4), (q1, q0, 2.4, 0.0), (q0, q1, 0.0, 2.4)] { gl.bind_framebuffer(c::FB, &to.f); self.bind(1, c::T2, &from.t); b.f2(&gl, "uStep", dx / q0.w as f64, dy / q0.h as f64); gl.draw_arrays(c::TRI, 0, 3); } }
        gl.bind_framebuffer(c::READ_FB, &paper.f); gl.bind_framebuffer(0x8CA9, &NONE); gl.blit_framebuffer(0, 0, paper.w, paper.h, 0, 0, paper.w, paper.h, c::COLOR_BIT, 0x2600); gl.bind_framebuffer(c::FB, &NONE); gl.viewport(0, 0, paper.w, paper.h);
        if !s.glass.is_empty() { gl.enable(c::BLEND); gl.bind_vertex_array(&self.full); let g = &self.glass; self.common(g); g.i(&gl, "uSharp", 1); self.bind(1, c::T2, &paper.t); g.i(&gl, "uSoft", 2); self.bind(2, c::T2, &self.soft[1].as_ref().unwrap().t); for q in &s.glass { let r = q.r.min(q.w / 2.0).min(q.h / 2.0); let (cx, cy) = (q.x + q.w / 2.0, q.y + q.h / 2.0); g.f4(&gl, "uRect", [cx, cy, q.w / 2.0, q.h / 2.0]); g.f(&gl, "uRadius", r); g.f(&gl, "uBezel", (q.w.min(q.h) * 0.3).min(17.0)); g.f(&gl, "uThick", 14.0); g.f(&gl, "uAlpha", q.alpha); g.f(&gl, "uFrost", 0.85); g.f(&gl, "uHover", q.hover); g.f2(&gl, "uPointer", s.pointer.0 - cx, s.pointer.1 - cy); gl.draw_arrays(c::STRIP, 0, 4); } }
        gl.disable(c::BLEND); gl.bind_vertex_array(&NONE); let _ = self.idx.is_null();
    }
    /// is anything still on its way to the maps
    pub fn settled(&self) -> bool { self.short == 0 && self.ground_in && self.come.borrow().is_empty() }
    /// the height of what stands here in screen px
    pub fn tall(&self, s: u16) -> f64 { self.pics[s as usize].tall() }
}
