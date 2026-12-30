// Plays one chapter in the real page: reads, answers, opens every inside, does each task, and reports what broke or did not fit.
// It waits for what should happen, not for a time; the limits are long, so that other work on the computer does not count.
window.walk = async (ch, steps, from = 0, to = 99) => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), st = (c = 'state') => JSON.parse(ink(c)), $ = (q) => document.querySelector(q), bad = [], seen = (e) => e && !e.closest('.off') && getComputedStyle(e).visibility !== 'hidden';
  const fits = (q, w) => { const e = $(q); if (!seen(e)) return; const b = e.getBoundingClientRect(); if (b.left < -1 || b.right > innerWidth + 1 || b.top < -1 || b.bottom > innerHeight + 1) bad.push(`${w}: ${q} goes off the screen ${[b.left, b.top, b.right, b.bottom].map(Math.round)}`); return b; };
  const until = async (f, ms) => { const t = performance.now(); while (performance.now() - t < ms) { if (f()) return true; await wait(40); } return false; };
  if (from === 0) { st(`begin ${ch} 0`); await until(() => seen($('#voice')) && st().mode === 'Play' && $('#voice p'), 40000); await wait(300); }
  for (let i = from; i < Math.min(steps.length, to); i++) {
    const s = steps[i], w = `${ch + 1}.${i + 1}`; if (!(await until(() => st().i === i && st().ch === ch, 40000))) { bad.push(`${w}: never came, the story is at ${st().ch + 1}.${st().i + 1}`); ink(`begin ${ch} ${i}`); await wait(2500); }
    await until(() => $('#voice p')?.textContent === (s.ask ? s.ask[0] : s.t), 20000); const say = $('#voice p')?.textContent; if (say !== (s.ask ? s.ask[0] : s.t)) bad.push(`${w}: says "${say}"`);
    if (s.tip && !s.ask && $('#voice .tip')?.textContent !== s.tip) bad.push(`${w}: the tip is missing`); if (s.goal && !$('#voice .goals li')) bad.push(`${w}: the goal is not shown`);
    if (s.put) await wait(450); const v = fits('#voice', w); if (!seen($('#voice'))) bad.push(`${w}: no voice`); else if (v.height > innerHeight * .5) bad.push(`${w}: the voice is ${Math.round(v.height)} high`);
    const d = fits('#dock', w); fits('#dials', w); if (d && v && d.top < v.bottom - 1 && d.bottom > v.top + 1 && d.left < v.right && d.right > v.left) bad.push(`${w}: shelf over voice`); if (s.put && !seen($('#dock'))) bad.push(`${w}: no shelf`);
    if (s.ask) { const c = $('#voice .choices [data-a="0"]'); if (!c) bad.push(`${w}: no right answer`); else { const x = $('#voice .choices [data-a="1"]'); x?.click(); if (st().i !== i) bad.push(`${w}: a wrong answer went on`); c.click(); await wait(60); const n = $('#voice button.next'); if (!n) bad.push(`${w}: no way on`); fits('#voice', w + ' answered'); window.hold && (await wait(window.hold)); n?.click(); } }
    else if (s.look) { // as a player does it: "Look inside", then always the dark button, until the story takes over again
      const b = $('#voice [data-do="open"]'); if (!b) bad.push(`${w}: no way inside`); b?.click(); await until(() => st().mode === 'Inside', 20000); await wait(500); if (st().mode !== 'Inside') bad.push(`${w}: ${s.look} did not open`); let path = [], n = 0;
      for (; n < 9 && st().mode === 'Inside'; n++) { fits('#inside', w); if (!$('#inside footer p')?.textContent || !$('#inside .look')?.textContent) bad.push(`${w}: a page without words`); path.push($('#inside nav b')?.textContent); const on = [...document.querySelectorAll('#inside .way button')], out = on.find((e) => e.dataset.do === 'in-out'), go = on.find((e) => e.dataset.do === 'in-at'); if (!on.length) { bad.push(`${w}: a dead end at ${path}`); break; } (out || go).click(); await wait(420); }
      if (st().mode === 'Inside') bad.push(`${w}: ${n} pages and still inside: ${path}`); if (!(await until(() => st().i !== i || st().ch !== ch, 40000))) { bad.push(`${w}: looking inside ${s.look} did not count, went through ${path}`); ink('skip'); } }
    else if (s.code) { const b = $('#voice [data-do="code"]'); if (!b) bad.push(`${w}: no way to the editor`); b?.click(); await wait(500); if (!seen($('#desk'))) bad.push(`${w}: the editor did not open`); fits('#desk > *', w); $('[data-do="d-close"]')?.click(); await wait(400); ink('solve'); if (!(await until(() => st().i !== i || st().ch !== ch, 40000))) { bad.push(`${w}: the exercise did not count`); ink('skip'); } }
    else if ($('#voice button.next')) { $('#voice button.next').click(); }
    else { ink('solve'); let ok = false; for (let k = 0; k < 14 && !ok; k++) { ink('run 2'); await wait(30); ok = st().i !== i || st().ch !== ch; } if (!ok) { const q = st(); bad.push(`${w}: not reached after 28 s (held ${q.held}, p95 ${q.p95}, err ${q.err})`); ink('skip'); } }
    if (i === steps.length - 1 && !(await until(() => st().i !== i || st().ch !== ch, 40000))) bad.push(`${w}: the chapter does not end`);
  }
  const cut = ink('cut'); if (cut) bad.push('cut short: ' + cut);
  if (to < steps.length && from > 0) { ink(`begin ${ch} 0`); await wait(900); ink(`begin ${ch} ${to}`); await wait(1600); if (seen($('#leaf')) && $('#leaf').textContent) bad.push('the chapter title stays when another place is chosen'); }
  const q = st(); return { ch: ch + 1, bad, glerr: q.glerr, fps: q.fps, nodes: q.nodes };
};
