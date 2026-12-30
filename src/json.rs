//! JSON, read and written. Objects keep their order.
use std::fmt::Write;

#[derive(Clone, Debug, PartialEq, Default)]
pub enum Json { #[default] Null, Bool(bool), Num(f64), Str(String), Arr(Vec<Json>), Obj(Vec<(String, Json)>) }
pub static NULL: Json = Json::Null;

impl Json {
    pub fn parse(s: &str) -> Result<Json, String> { let b = s.as_bytes(); let mut p = P { b, i: 0 }; let v = p.value()?; p.ws(); if p.i < b.len() { return Err(format!("left over at {}", p.i)); } Ok(v) }
    pub fn get(&self, k: &str) -> &Json { match self { Json::Obj(o) => o.iter().find(|(n, _)| n == k).map(|(_, v)| v).unwrap_or(&NULL), _ => &NULL } }
    pub fn at(&self, i: usize) -> &Json { match self { Json::Arr(a) => a.get(i).unwrap_or(&NULL), _ => &NULL } }
    pub fn has(&self, k: &str) -> bool { matches!(self, Json::Obj(o) if o.iter().any(|(n, _)| n == k)) }
    pub fn str(&self) -> &str { match self { Json::Str(s) => s, _ => "" } }
    pub fn opt(&self) -> Option<&str> { match self { Json::Str(s) => Some(s), _ => None } }
    pub fn num(&self) -> f64 { match self { Json::Num(n) => *n, Json::Bool(b) => *b as u8 as f64, _ => 0.0 } }
    pub fn num_or(&self, d: f64) -> f64 { match self { Json::Num(n) => *n, _ => d } }
    pub fn arr(&self) -> &[Json] { match self { Json::Arr(a) => a, _ => &[] } }
    pub fn obj(&self) -> &[(String, Json)] { match self { Json::Obj(o) => o, _ => &[] } }
    pub fn null(&self) -> bool { matches!(self, Json::Null) }
    pub fn yes(&self) -> bool { match self { Json::Null => false, Json::Bool(b) => *b, Json::Num(n) => *n != 0.0, Json::Str(s) => !s.is_empty(), _ => true } }
    /// the way a person would write it: used for option names, which are sometimes numbers
    pub fn text(&self) -> String { match self { Json::Str(s) => s.clone(), v => v.write() } }
    pub fn set(&mut self, k: &str, v: Json) { if !matches!(self, Json::Obj(_)) { *self = Json::Obj(vec![]); } if let Json::Obj(o) = self { match o.iter_mut().find(|(n, _)| n == k) { Some(e) => e.1 = v, None => o.push((k.into(), v)) } } }
    pub fn drop(&mut self, k: &str) { if let Json::Obj(o) = self { o.retain(|(n, _)| n != k); } }
    pub fn write(&self) -> String { let mut s = String::new(); self.put(&mut s); s }
    fn put(&self, s: &mut String) {
        match self {
            Json::Null => s.push_str("null"), Json::Bool(b) => s.push_str(if *b { "true" } else { "false" }),
            Json::Num(n) => { if !n.is_finite() { s.push_str("null") } else if n.fract() == 0.0 && n.abs() < 1e15 { let _ = write!(s, "{}", *n as i64); } else { let _ = write!(s, "{}", n); } }
            Json::Str(t) => quote(t, s),
            Json::Arr(a) => { s.push('['); for (i, v) in a.iter().enumerate() { if i > 0 { s.push(','); } v.put(s); } s.push(']'); }
            Json::Obj(o) => { s.push('{'); for (i, (k, v)) in o.iter().enumerate() { if i > 0 { s.push(','); } quote(k, s); s.push(':'); v.put(s); } s.push('}'); }
        }
    }
}
impl From<&str> for Json { fn from(s: &str) -> Self { Json::Str(s.into()) } }
impl From<String> for Json { fn from(s: String) -> Self { Json::Str(s) } }
impl From<f64> for Json { fn from(n: f64) -> Self { Json::Num(n) } }
impl From<bool> for Json { fn from(b: bool) -> Self { Json::Bool(b) } }
impl From<Vec<Json>> for Json { fn from(a: Vec<Json>) -> Self { Json::Arr(a) } }

pub fn quote(t: &str, s: &mut String) {
    s.push('"');
    for c in t.chars() { match c { '"' => s.push_str("\\\""), '\\' => s.push_str("\\\\"), '\n' => s.push_str("\\n"), '\r' => s.push_str("\\r"), '\t' => s.push_str("\\t"), c if (c as u32) < 32 || c == '\u{2028}' || c == '\u{2029}' => { let _ = write!(s, "\\u{:04x}", c as u32); } c => s.push(c) } }
    s.push('"');
}

struct P<'a> { b: &'a [u8], i: usize }
impl P<'_> {
    fn ws(&mut self) { while self.i < self.b.len() && matches!(self.b[self.i], b' ' | b'\n' | b'\r' | b'\t') { self.i += 1; } }
    fn peek(&self) -> u8 { *self.b.get(self.i).unwrap_or(&0) }
    fn word(&mut self, w: &str, v: Json) -> Result<Json, String> { if self.b[self.i..].starts_with(w.as_bytes()) { self.i += w.len(); Ok(v) } else { Err(format!("odd word at {}", self.i)) } }
    fn value(&mut self) -> Result<Json, String> {
        self.ws();
        match self.peek() {
            b'{' => { self.i += 1; let mut o = vec![]; self.ws(); if self.peek() == b'}' { self.i += 1; return Ok(Json::Obj(o)); } loop { self.ws(); let k = self.string()?; self.ws(); if self.peek() != b':' { return Err(format!("no colon at {}", self.i)); } self.i += 1; let v = self.value()?; o.push((k, v)); self.ws(); match self.peek() { b',' => self.i += 1, b'}' => { self.i += 1; return Ok(Json::Obj(o)); } _ => return Err(format!("bad object at {}", self.i)) } } }
            b'[' => { self.i += 1; let mut a = vec![]; self.ws(); if self.peek() == b']' { self.i += 1; return Ok(Json::Arr(a)); } loop { a.push(self.value()?); self.ws(); match self.peek() { b',' => self.i += 1, b']' => { self.i += 1; return Ok(Json::Arr(a)); } _ => return Err(format!("bad list at {}", self.i)) } } }
            b'"' => Ok(Json::Str(self.string()?)), b't' => self.word("true", Json::Bool(true)), b'f' => self.word("false", Json::Bool(false)), b'n' => self.word("null", Json::Null),
            _ => { let a = self.i; while matches!(self.peek(), b'-' | b'+' | b'.' | b'e' | b'E' | b'0'..=b'9') { self.i += 1; } std::str::from_utf8(&self.b[a..self.i]).ok().and_then(|s| s.parse().ok()).map(Json::Num).ok_or(format!("bad value at {a}")) }
        }
    }
    fn hex(&mut self) -> Result<u32, String> { let r = self.b.get(self.i..self.i + 4).and_then(|h| std::str::from_utf8(h).ok()).and_then(|h| u32::from_str_radix(h, 16).ok()).ok_or("bad escape")?; self.i += 4; Ok(r) }
    fn string(&mut self) -> Result<String, String> {
        if self.peek() != b'"' { return Err(format!("no string at {}", self.i)); }
        self.i += 1; let mut out: Vec<u8> = vec![]; let mut buf = [0u8; 4];
        loop {
            let c = *self.b.get(self.i).ok_or("open string")?; self.i += 1;
            match c {
                b'"' => return String::from_utf8(out).map_err(|_| "not text".into()),
                b'\\' => { let e = self.peek(); self.i += 1; let ch = match e { b'n' => '\n', b't' => '\t', b'r' => '\r', b'b' => '\u{8}', b'f' => '\u{c}', b'u' => { let mut u = self.hex()?; if (0xd800..0xdc00).contains(&u) && self.b[self.i..].starts_with(b"\\u") { self.i += 2; let l = self.hex()?; u = 0x10000 + ((u - 0xd800) << 10) + (l.wrapping_sub(0xdc00) & 0x3ff); } char::from_u32(u).unwrap_or('\u{fffd}') } c => c as char }; out.extend_from_slice(ch.encode_utf8(&mut buf).as_bytes()); }
                c => out.push(c),
            }
        }
    }
}
