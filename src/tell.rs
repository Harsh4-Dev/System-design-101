//! The story that plays by itself, like a lesson: every sentence is spoken and followed on the page, every task is done
//! before the eyes of the player, every question waits for an answer. The player can stop it and take over at any time.
use crate::{app::*, editor, json::Json, story, ui::{button, hide, icon}, web::*, words::*};
use std::collections::VecDeque;

#[derive(Clone)]
enum Beat {
    /// a sentence: where it stands, what is read, what is spoken
    Say(Option<El>, String, String),
    Pause(f64), Select(Option<String>), Solve, Open(String), Onward, Write(String), Type(String), Typed, Run, Judge(f64), Pass, Choose(f64), Next,
}
#[derive(Default)]
pub struct Tell {
    /// on: the story tells itself. rest: stopped by the button. nap: the player does this step alone
    pub on: bool, pub rest: bool, pub nap: bool, pub guest: bool, quiet: bool, q: VecDeque<Beat>, going: bool, loud: bool, t: f64, idle: f64, tries: u8, at: (usize, usize), typed: Option<(Vec<char>, f64, f64)>, intro: Option<String>, lead: f64,
    /// what did not go by itself, for the tests
    pub forced: Vec<String>,
    over: bool, begun: bool, bad: u8, now: Option<Utter>, ear: Option<[wasm_bindgen::JsValue; 3]>, voice: Option<Option<Voice>>,
}
impl Tell { pub fn setup(&mut self, quiet: bool) { self.quiet = quiet; if let Some(s) = speech() { let _ = s.voices(); } } pub fn live(&self) -> bool { self.on && !self.rest && !self.nap } pub fn holds(&self) -> bool { self.on && !self.nap && !self.q.is_empty() } }

impl App {
    // ---- the two buttons
    pub fn tell_press(&mut self) {
        if self.mode == Mode::Title { self.tell.on = true; self.tell.rest = false; self.act("go", "", None); } else if self.tell.live() { self.tell.rest = true; self.hush(); } else { let new = !self.tell.on || self.tell.nap; self.tell.on = true; self.tell.rest = false; self.tell.nap = false; if new || self.tell.q.is_empty() { self.tell_here(); } } self.tell_face();
    }
    pub fn tell_sound(&mut self) { self.tell.quiet = !self.tell.quiet; let q = self.tell.quiet; self.data.set("quiet", Json::Bool(q)); if q { self.cut_off(); self.tell.loud = false; } self.tell_face(); }
    /// the player does something alone: the story waits until the next step
    pub fn tell_nap(&mut self) { if self.tell.on { self.hush(); self.tell.q.clear(); self.tell.typed = None; self.tell.nap = true; if self.tell.rest { self.tell.on = false; self.tell.rest = false; self.tell.nap = false; } self.tell_face(); } }
    pub fn tell_off(&mut self) { self.hush(); self.tell.q.clear(); self.tell.typed = None; self.tell.on = false; self.tell.rest = false; self.tell.nap = false; self.tell_face(); }
    pub fn tell_face(&mut self) {
        let play = self.mode != Mode::Title; let live = self.tell.live(); let c = self.ui.root.classes(); c.toggle("telling", live); c.toggle("watch", self.tell.on); let n = story::chapter(self.st.ch).get("steps").arr().len().max(1) as f64; let p = 126.0 * (1.0 - (self.st.i as f64 / n).min(1.0));
        if let Some(b) = query("#tell") { hide(&b, !play); let (i, l) = if live { ("pause", "Pause the story") } else { ("play", "Let the story play by itself") }; b.set_attr("aria-label", l); b.set_attr("title", l); b.set_html(&format!("{}{}", if self.tell.on { format!("<svg class=\"ring\" viewBox=\"0 0 46 46\" aria-hidden=\"true\"><circle cx=\"23\" cy=\"23\" r=\"20\" stroke-dasharray=\"126\" stroke-dashoffset=\"{p:.0}\"/></svg>") } else { String::new() }, icon(i))); }
        if let Some(b) = query("#sound") { hide(&b, !play || !self.tell.on); let (i, l) = if self.tell.quiet { ("mute", "Voice on") } else { ("sound", "Voice off") }; b.set_attr("aria-label", l); b.set_attr("title", l); b.set_html(&icon(i)); } self.ui.fresh();
    }

    // ---- the voice
    fn best_voice(&mut self) -> Option<Voice> { if let Some(v) = &self.tell.voice { return v.clone(); } let l = speech()?.voices(); let near = self.tell.bad > 1; let mut best: (i32, Option<Voice>) = (0, None); for i in 0..l.len() { if let Some(v) = l.at(i) { let r = voice(&v.name(), &v.lang(), v.near(), near); if r > best.0 { best = (r, Some(v)); } } } if l.len() > 0 { self.tell.voice = Some(best.1.clone()); } best.1 }
    /// speak a text; false if there is no voice, and then it is read in silence
    fn utter(&mut self, t: &str) -> bool {
        self.cut_off(); self.tell.over = false; self.tell.begun = false; if self.tell.quiet || t.is_empty() || self.tell.bad > 4 { return false; } let Some(s) = speech() else { return false }; let Ok(u) = Utter::new(&aloud(t)) else { return false }; match self.best_voice() { Some(v) => { u.set_voice(&v); u.set_lang(&v.lang()); } None => u.set_lang("en-US") } u.set_rate(0.98);
        let e = self.tell.ear.get_or_insert_with(|| [call(|_| with(|a| a.tell.begun = true)), call(|_| with(|a| { a.tell.over = true; a.tell.bad = 0; })), call(|_| with(|a| { a.tell.loud = false; a.tell.lead = 0.0; a.tell.bad += 1; a.tell.voice = None; }))]); u.set_onstart(&e[0]); u.set_onend(&e[1]); u.set_onerror(&e[2]); s.resume(); s.speak(&u); self.tell.now = Some(u); true
    }
    fn cut_off(&mut self) { if let Some(u) = self.tell.now.take() { let n = wasm_bindgen::JsValue::NULL; u.set_onstart(&n); u.set_onend(&n); u.set_onerror(&n); if let Some(s) = speech() { s.cancel(); } } }
    fn hush(&mut self) { self.cut_off(); self.tell.going = false; self.tell.loud = false; self.tell.lead = 0.0; }
    /// before a chapter: its name
    pub fn tell_title(&mut self, ch: usize) { if self.tell.live() { self.hush(); self.tell.q.clear(); let n = story::chapter(ch).get("name").str(); self.tell.intro = Some(if story::is_free(ch) { format!("{n}.") } else { format!("Chapter {}. {n}.", ch + 1) }); } }

    // ---- what is said
    /// put a text on the page in sentences, and say them one after another
    fn lines(&self, el: Option<El>, text: &str) -> Vec<Beat> {
        let l = sentences(text); if let Some(e) = &el { e.set_html(&l.iter().map(|s| format!("<span>{}</span>", esc(s))).collect::<String>()); e.classes().toggle("told", true); let q = e.query_all("span"); l.iter().enumerate().map(|(i, s)| Beat::Say(q.item(i as u32), s.to_string(), s.to_string())).collect() } else { l.iter().map(|s| Beat::Say(None, s.to_string(), s.to_string())).collect() }
    }
    fn theory(&self, s: &Json) -> Vec<Beat> { let t = s.get("th"); if t.null() { return vec![]; } let v = &self.ui.voice; let n = format!("{}.", t.at(0).str()); let mut b = vec![Beat::Pause(0.35), Beat::Say(v.query(".fact b"), n.clone(), n)]; b.extend(self.lines(v.query(".fact span"), t.at(1).str())); b }
    fn tell_here(&mut self) { if !self.tell.live() { return; } if self.desk.on() { self.tell_desk(); } else if self.mode == Mode::Inside { self.tell_page(); } else { self.tell_step(); } }
    /// a new step: say it, explain it, do it
    pub fn tell_step(&mut self) {
        if !self.tell.on { return; } if self.tell.rest { self.tell.q.clear(); self.tell.typed = None; self.tell.guest = false; self.tell_face(); return; } self.tell.nap = false; let at = (self.st.ch, self.st.i); if self.tell.at != at { self.tell.at = at; self.tell.tries = 0; } if self.tell.going { self.hush(); } self.tell.q.clear(); self.tell.typed = None; self.tell.guest = false; self.tell.idle = 0.0; self.tell_face(); let s = self.st.step(); if s.null() { return; }
        let v = self.ui.voice.clone(); let ask = s.get("ask"); let mut q = self.lines(v.query("p"), if ask.null() { s.get("t").str() } else { ask.at(0).str() });
        if !ask.null() { let l = v.query_all(".choices button"); for i in 0..l.length() { if let Some(b) = l.item(i) { let t = ask.at(1 + b.attr("data-a").and_then(|a| a.parse().ok()).unwrap_or(0)).str().to_string(); q.push(Beat::Say(Some(b), t.clone(), format!("{t}."))); } } q.push(Beat::Choose(11.0)); self.tell.q = q.into(); return; }
        let mut th = self.theory(s); let pick = Some(s.get("pick")).filter(|p| !p.null()).or_else(|| s.get("fix").arr().iter().map(|f| f.get("pick")).find(|p| !p.null())).map(|p| p.at(0).str().to_string());
        let act = |q: &mut Vec<Beat>| { if let Some(p) = &pick { q.extend([Beat::Select(Some(p.clone())), Beat::Pause(1.5), Beat::Solve, Beat::Pause(1.9), Beat::Select(None)]); } else { q.push(Beat::Solve); } };
        if self.st.reads() { q.append(&mut th); q.extend([Beat::Pause(0.9), Beat::Next]); } else if let Some(l) = s.get("look").opt() { q.append(&mut th); q.extend([Beat::Pause(0.5), Beat::Open(l.into())]); } else if let Some(c) = s.get("code").opt() { q.append(&mut th); q.extend([Beat::Pause(0.4), Beat::Write(c.into())]); } else if s.has("goal") { q.append(&mut th); q.push(Beat::Pause(0.3)); act(&mut q); } else if s.has("put") || s.has("wire") || s.has("pick") { act(&mut q); q.append(&mut th); q.push(Beat::Pause(0.6)); } else { q.append(&mut th); }
        self.tell.q = q.into();
    }
    /// a page inside a machine: what it is, how to read the picture, then on
    pub fn tell_page(&mut self) {
        if self.tell.on && self.tell.rest { self.tell.q.clear(); } if !self.tell.live() || self.mode != Mode::Inside { return; } if self.tell.going { self.hush(); } self.tell.q.clear(); let Some(f) = query("#inside footer") else { return }; let Some((say, see)) = self.inn_words() else { return }; let on = self.inn_towards(); let mut q = vec![Beat::Pause(0.8)]; q.extend(self.lines(f.query("p"), &say)); if !on && !see.is_empty() { q.push(Beat::Pause(0.3)); q.extend(self.lines(f.query(".look span"), &see)); } q.extend([Beat::Pause(if on { 0.5 } else { 2.2 }), Beat::Onward]); self.tell.q = q.into();
    }
    /// an exercise: the task, the way to solve it while the code is written, then the tests
    fn tell_desk(&mut self) {
        let Some(c) = self.desk_task() else { self.tell.q.clear(); return }; if self.tell.going { self.hush(); } self.tell.guest = true; let py = self.desk_py(); let code = c.get(if py { "py" } else { "js" }).str().to_string(); self.desk_blank(); let mut q = vec![Beat::Pause(0.6)]; let l = query("#desk .task").map(|t| t.query_all("p"));
        for (i, s) in c.get("say").arr().iter().enumerate() { let e = l.as_ref().and_then(|l| l.item(i as u32)); let t = editor::plain(s.str(), py); q.push(Beat::Say(e, t.clone(), t)); } q.push(Beat::Type(code));
        for h in c.get("hints").arr() { q.push(Beat::Say(None, h.str().into(), editor::spoken(h.str(), py))); } q.extend([Beat::Typed, Beat::Pause(0.8), Beat::Run, Beat::Judge(40.0), Beat::Pause(2.4), Beat::Pass]); self.tell.q = q.into();
    }
    /// after an answer: why it is right, and the theory behind it
    pub fn tell_why(&mut self) { if !self.tell.on || self.tell.rest { return; } self.tell.nap = false; self.hush(); let s = self.st.step(); let mut q = self.lines(self.ui.voice.query(".why"), s.get("why").str()); q.extend(self.theory(s)); q.extend([Beat::Pause(1.0), Beat::Next]); self.tell.q = q.into(); self.tell_face(); }
    /// the desk was closed by hand: the story goes on without it
    pub fn tell_leave(&mut self) { if self.tell.guest { self.tell.guest = false; self.tell.typed = None; self.hush(); self.tell.q = [Beat::Pass].into(); } }

    // ---- the beat
    pub fn tell_tick(&mut self, dt: f64) {
        self.st.hold = self.tell.holds(); if !self.tell.live() || self.mode == Mode::Title { return; }
        if let Some(t) = self.tell.intro.take() { let loud = self.utter(&t); self.tell.lead = if loud { seconds(&t) * 1.8 } else { 0.0 }; } if self.tell.lead > 0.0 { self.tell.lead -= dt; if self.tell.over { self.tell.lead = self.tell.lead.min(0.25); } return; } if self.wash || self.ui.is_open() { return; }
        if let Some((c, n, rate)) = &mut self.tell.typed { let was = *n as usize; *n += dt * *rate; let k = (*n as usize).min(c.len()); if k > was { let t: String = c[..k].iter().collect(); if k == c.len() { self.tell.typed = None; } self.desk_show(&t); } }
        let Some(b) = self.tell.q.front().cloned() else { self.tell_wait(dt); return }; self.tell.idle = 0.0;
        match b {
            Beat::Say(el, shown, loud) => {
                if !self.tell.going { if let Some(e) = &el { e.classes().toggle("on", true); } else if self.desk.on() { self.desk_note(&shown); } self.tell.going = true; self.tell.t = 0.0; self.tell.loud = self.utter(&loud); return; }
                self.tell.t += dt; let (t, need) = (self.tell.t, seconds(&shown)); if self.tell.loud && !self.tell.begun && t > 3.5 { self.tell.loud = false; self.tell.bad += 1; self.cut_off(); } if !(if self.tell.loud { self.tell.over || t > need * 2.5 + 4.0 } else { t >= need }) { return; }
                if let Some(e) = &el { e.classes().toggle("on", false); e.classes().toggle("was", true); } self.tell.going = false; self.tell.q.pop_front();
            }
            Beat::Pause(s) => { if s > dt { self.tell.q[0] = Beat::Pause(s - dt); } else { self.tell.q.pop_front(); } }
            Beat::Choose(s) => { if s > dt { self.tell.q[0] = Beat::Choose(s - dt); } else { self.tell.q.pop_front(); let e = self.ui.voice.query(".choices [data-a=\"0\"]"); self.answer("0", e); } }
            Beat::Typed => if self.tell.typed.is_none() { self.tell.q.pop_front(); }
            Beat::Judge(s) => if !self.desk.on() || !self.desk_busy() || s <= dt { self.tell.q.pop_front(); } else { self.tell.q[0] = Beat::Judge(s - dt); }
            b => { self.tell.q.pop_front(); match b {
                Beat::Select(id) => self.select(id.filter(|i| self.g.sim.get(i).is_some())),
                Beat::Solve => { self.placing = None; let s = self.st.step(); self.st.solve(&mut self.g, s, false); self.events(); self.dock(); if self.sel.is_some() { self.card(); } }
                Beat::Open(l) => { self.open(l.split('/').next().unwrap_or("")); if self.mode != Mode::Inside { self.st.visited.insert(l); } }
                Beat::Onward => if self.inn_towards() { self.inn_next(); } else { self.close_inside(); }
                Beat::Write(c) => { self.write(&c); self.tell_desk(); }
                Beat::Type(c) => { let c: Vec<char> = c.chars().collect(); let left: f64 = self.tell.q.iter().map(|b| if let Beat::Say(_, s, _) = b { seconds(s) } else { 0.0 }).sum(); let rate = (c.len() as f64 / left.max(4.0)).max(26.0); self.desk_side("code"); self.tell.typed = Some((c, 0.0, rate)); }
                Beat::Run => self.desk_test(), Beat::Pass => { self.tell.guest = false; self.st.solved = true; self.close_desk(); }
                Beat::Next => { let (c, i) = (self.st.ch, self.st.i); self.next(); if (self.st.ch, self.st.i) == (c, i) && !self.st.over() && self.st.live { self.st.enter(&mut self.g, i + 1); self.events(); } } _ => {} } }
        } self.st.hold = self.tell.holds();
    }
    /// everything is said: the numbers have to come right. If that takes too long, help, and at last go on
    fn tell_wait(&mut self, dt: f64) {
        let s = self.st.step(); if s.null() || self.st.leave.is_some() || !self.st.live { return; } if self.desk.on() && self.st.solved { self.close_desk(); } self.tell.idle += dt; let limit = if s.has("goal") { 30.0 } else if s.has("wait") { s.get("wait").num() + 6.0 } else { 2.5 }; if self.tell.idle < limit { return; } self.tell.idle = 0.0; self.tell.tries += 1; self.tell.forced.push(format!("{}.{}", self.st.ch + 1, self.st.i + 1));
        if self.tell.tries > 2 { self.tell.tries = 0; let i = self.st.i + 1; self.st.enter(&mut self.g, i); self.events(); } else if s.has("goal") { self.st.solve(&mut self.g, s, false); self.events(); self.dock(); } else { self.tell_here(); }
    }
}
/// the exact words of the theory, with the place they come from
pub fn theory(s: &Json) -> String { let t = s.get("th"); if t.null() { return String::new(); } let src = esc(t.at(2).str()); format!("<p class=\"fact\"><b>{}.</b> <span>{}</span> {}</p>", esc(t.at(0).str()), esc(t.at(1).str()), match t.at(3).opt() { Some(u) => format!("<a href=\"{}\" target=\"_blank\" rel=\"noopener\">{src}</a>", esc(u)), None => format!("<cite>{src}</cite>") }) }
/// the two ways to begin
pub fn doors(on: bool) -> String { format!("<div class=\"doors\">{}{}</div>", button("go", "", "pill", "", if on { "Continue" } else { "Begin" }), button("tell", "", "pill line", "", &format!("{} Watch", icon("play")))) }
