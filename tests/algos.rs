//! The algorithms give the same numbers as the first version of the game did (tests/algos.txt was written by it).
use inkwork::algos::*;
#[test]
fn same_numbers() {
    let s: Vec<Srv> = [("s1", 1.0), ("s2", 3.75), ("s3", 1.0), ("big", 13.3)].iter().map(|(i, w)| Srv::new(i, *w)).collect(); let mut bad = vec![];
    for l in include_str!("algos.txt").lines() { let w: Vec<&str> = l.split(' ').collect(); let want: Vec<f64> = w[2..].iter().map(|x| x.parse().unwrap()).collect(); let got = match w[0] { "s" => shares(w[1], &s), "m" => vec![moved(w[1], 5)], _ => vec![hit_rate(w[1], 200)] }; if got.iter().zip(&want).any(|(a, b)| (a - b).abs() > 2e-6) { bad.push(format!("{l}\n   got {got:?}")); } }
    assert!(bad.is_empty(), "{}", bad.join("\n"));
}
