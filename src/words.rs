//! Words for the ear: a text cut into sentences, signs turned into words, and how long it takes to read them.

/// the sentences of a text; put together again they are the text
pub fn sentences(s: &str) -> Vec<&str> {
    let c: Vec<(usize, char)> = s.char_indices().collect(); let (mut v, mut a, mut i) = (vec![], 0, 0); while i < c.len() { if matches!(c[i].1, '.' | '?' | '!') { let mut k = i + 1; while k < c.len() && matches!(c[k].1, '”' | '’' | ')' | '.' | '?' | '!') { k += 1; } if k < c.len() && c[k].1 == ' ' { while k < c.len() && c[k].1 == ' ' { k += 1; } if c.get(k).is_none_or(|n| !n.1.is_lowercase()) { let e = c.get(k).map_or(s.len(), |n| n.0); v.push(&s[a..e]); a = e; } } i = k; } else { i += 1; } }
    if !s[a..].trim().is_empty() { v.push(&s[a..]); } v
}
/// how a person would say it: signs become words
pub fn aloud(s: &str) -> String {
    let mut t = s.to_string(); for (a, b) in [("bⁿ", "b to the power of n"), (")ⁿ", "), to the power of n,"), ("62⁷", "62 to the power of 7"), (" × ", " times "), (" * ", " times "), (" / ", " divided by "), (" − ", " minus "), (" + ", " plus "), (" == ", " equals "), (" = ", " equals "), (" > ", " is greater than "), (" < ", " is less than "), (" % ", " modulo "), ("−", "minus "), ("+", "plus "), ("λ", "lambda"), (" ms", " milliseconds"), (" km", " kilometres"), ("“", ""), ("”", ""), ("…", "."), ("`", ""), ("SQL", "S Q L"), ("NoS Q L", "No S Q L"), ("mTLS", "mutual TLS"), ("/", " slash ")] { t = t.replace(a, b); }
    t.trim().to_string()
}
/// about 165 words a minute, and never too short to notice
pub fn seconds(s: &str) -> f64 { let n = s.split_whitespace().count() as f64; let l = s.chars().count() as f64; (n * 0.24 + l * 0.024 + 0.5).max(1.1) }
/// how good a voice is for telling a story: natural ones first, English only
pub fn voice(name: &str, lang: &str, near: bool, near_only: bool) -> i32 {
    let l = lang.to_lowercase(); if !l.starts_with("en") || near_only && !near { return -1; } let has = |v: &[&str]| v.iter().any(|q| name.contains(q));
    1 + if has(&["Natural"]) { 60 } else if has(&["Premium", "Enhanced", "Samantha", "Ava", "Serena", "Daniel", "Karen", "Moira"]) { 45 } else if name.starts_with("Google") { 40 } else if has(&["Microsoft"]) { 12 } else { 6 } + if l.contains("us") || l.contains("gb") { 5 } else { 0 } + if has(&["Multilingual"]) { 1 } else { 0 }
}
