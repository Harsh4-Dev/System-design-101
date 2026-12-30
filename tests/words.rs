//! The words: every page says what it is and how to read its picture, in short plain sentences; every task tells what to do.
use inkwork::{data, json::Json}; type Data = &'static Json;
fn pages(q: Data, p: String, f: &mut dyn FnMut(&str, Data)) { f(&p, q); for (k, v) in q.get("parts").obj() { pages(v, format!("{p}/{k}"), f); } }
/// the most words in one sentence
fn longest(s: &str) -> usize { s.split(['.', '?', '!', ':']).map(|q| q.split_whitespace().count()).max().unwrap_or(0) }

#[test]
fn every_page_teaches() {
    let (mut bad, mut n) = (vec![], 0); for (k, v) in data::library().obj() { pages(v, k.clone(), &mut |p, q| { n += 1; let (say, see) = (q.get("say").str(), q.get("see").str());
        if say.len() < 40 { bad.push(format!("{p}: says too little")); } if see.is_empty() { bad.push(format!("{p}: does not say how to read the picture")); } if say.len() + see.len() > 340 { bad.push(format!("{p}: {} letters are too many", say.len() + see.len())); }
        for s in [say, see] { if longest(s) > 24 { bad.push(format!("{p}: a sentence of {} words", longest(s))); } } if p.contains('/') && q.get("name").str().is_empty() { bad.push(format!("{p}: no name")); }
        if !q.has("live") && !q.has("map") && !q.has("art") && !q.get("list").arr().iter().any(|r| r.arr().len() > 3) { bad.push(format!("{p}: no picture")); } }); }
    println!("{n} pages"); assert!(n > 250); assert!(bad.is_empty(), "{} bad\n{}", bad.len(), bad.join("\n"));
}
#[test]
fn every_task_says_what_to_do() {
    let mut bad = vec![]; let mut n = 0; for (c, ch) in data::chapters().arr().iter().enumerate() { for (i, s) in ch.get("steps").arr().iter().enumerate() { n += 1; let t = if s.has("ask") { s.get("ask").at(0).str() } else { s.get("t").str() }; let w = format!("{}.{}", c + 1, i + 1);
        if t.len() < 12 || t.chars().count() > 240 { bad.push(format!("{w}: {} letters", t.len())); } if longest(t) > 24 { bad.push(format!("{w}: a sentence of {} words: {t}", longest(t))); } if s.has("ask") && s.get("why").str().is_empty() { bad.push(format!("{w}: no reason after the answer")); }
        if (s.has("goal") && !s.has("watch") || s.has("put") || s.has("wire") || s.has("pick")) && s.get("tip").str().is_empty() { bad.push(format!("{w}: a task without a tip: {t}")); } } }
    println!("{n} steps"); assert!(n > 250); assert!(bad.is_empty(), "{} bad\n{}", bad.len(), bad.join("\n"));
}
#[test]
fn every_step_has_its_theory() { // the exact idea, in one or two sentences, and where it is written down
    let mut bad = vec![]; let (mut n, mut all) = (0, 0); for (c, ch) in data::chapters().arr().iter().enumerate() { for (i, s) in ch.get("steps").arr().iter().enumerate() { all += 1; let w = format!("{}.{}", c + 1, i + 1); let t = s.get("th"); if t.null() { continue; } n += 1; let (name, text, src) = (t.at(0).str(), t.at(1).str(), t.at(2).str());
        if name.is_empty() || name.chars().count() > 34 { bad.push(format!("{w}: the name “{name}”")); } if text.chars().count() < 40 || text.chars().count() > 150 { bad.push(format!("{w}: {} letters", text.chars().count())); } if longest(text) > 24 { bad.push(format!("{w}: a sentence of {} words", longest(text))); } if src.len() < 4 { bad.push(format!("{w}: no source")); }
        if let Some(u) = t.at(3).opt() { if !u.starts_with("https://") { bad.push(format!("{w}: the link {u}")); } } } }
    println!("{n} of {all}"); assert!(all - n <= 2, "{} steps without theory", all - n); assert!(bad.is_empty(), "{} bad\n{}", bad.len(), bad.join("\n"));
}
#[test]
fn a_voice_can_read_everything() {
    use inkwork::words::*; let mut l: Vec<String> = vec![]; for (k, v) in data::library().obj() { pages(v, k.clone(), &mut |_, q| { l.push(q.get("say").str().into()); l.push(q.get("see").str().into()); }); }
    for ch in data::chapters().arr() { for s in ch.get("steps").arr() { for t in [s.get("t"), s.get("why"), s.get("th").at(0), s.get("th").at(1)] { l.push(t.str().into()); } for a in s.get("ask").arr() { l.push(a.str().into()); } } }
    let mut bad = vec![]; for t in l.iter().filter(|t| !t.is_empty()) { let v = sentences(t); if v.concat() != *t { bad.push(format!("cut wrongly: {t}")); } for s in v { if s.trim().is_empty() || seconds(s) > 14.0 { bad.push(format!("{:.0} s: {s}", seconds(s))); } let a = aloud(s); if let Some(c) = a.chars().find(|c| !c.is_ascii_alphanumeric() && !" .,:;!?’'-–()$%é&öäüí".contains(*c)) { bad.push(format!("“{c}” cannot be said: {a}")); } } }
    assert!(bad.is_empty(), "{} bad\n{}", bad.len(), bad.join("\n")); assert_eq!(sentences("The address is 203.0.113.7. Would you? “Yes.” No").len(), 4); assert_eq!(aloud("n × (n − 1) / 2"), "n times (n minus 1) divided by 2"); assert!(voice("Microsoft Ava Online (Natural)", "en-US", false, false) > voice("Google US English", "en-US", false, false)); assert!(voice("Anna", "de-DE", true, false) < 0 && voice("Google US English", "en-US", false, true) < 0);
}
