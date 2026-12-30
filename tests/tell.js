// Lets the story play a chapter by itself, without a single press, and reports where it got stuck, what did not fit and what was not read out.
window.tell = async (ch, steps, speed = 36) => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), st = (c = 'state') => JSON.parse(ink(c)), $ = (q) => document.querySelector(q), bad = [], seen = (e) => e && !e.closest('.off') && getComputedStyle(e).visibility !== 'hidden';
  ink('forced'); ink('speed 1'); if (!$('#ui').classList.contains('telling')) ink('act tell'); ink(`begin ${ch} 0`); ink(`speed ${speed}`); for (let k = 0; k < 400 && (st().ch !== ch || st().i !== 0); k++) await wait(16); let last = -1, t = performance.now(), read = new Set(), pages = 0, page = '', typed = 0, right = 0; const t0 = t;
  while (performance.now() - t0 < 500000) {
    const q = st(); if (q.ch !== ch || q.i >= steps.length) break; if (q.i !== last) { if (last >= 0 && q.i !== last + 1) bad.push(`${ch + 1}.${last + 1}: went to ${q.i + 1}`); last = q.i; t = performance.now(); }
    if (performance.now() - t > 90000) { bad.push(`${ch + 1}.${q.i + 1}: stuck, ${q.mode}`); break; }
    const e = $('.told > .on, .fact b.on, .choices .on'); if (e) { read.add(q.i); const v = $(q.mode === 'Inside' ? '#inside footer' : '#voice'), b = v?.getBoundingClientRect(); if (seen(v) && b.height > 0 && (b.top < 0 || b.bottom > innerHeight + 1 || b.height > innerHeight * .58)) bad.push(`${ch + 1}.${q.i + 1}: ${v.id || 'page'} is ${Math.round(b.height)} high`); }
    const n = $('#inside nav b')?.textContent ?? ''; if (n && n !== page) pages++; page = n; if ($('#desk textarea')?.value) typed = Math.max(typed, 1); if ($('.choices .right')) right = 1; await wait(16);
  }
  ink('speed 1'); const f = ink('forced'); if (f) bad.push('forced: ' + f); if (last < steps.length - 1) bad.push(`ended at ${last + 1} of ${steps.length}`); steps.forEach((s, i) => { if (!read.has(i) && i < last) bad.push(`${ch + 1}.${i + 1}: nothing was read`); }); if (steps.some((s) => s.look) && !pages) bad.push('no page was shown'); if (steps.some((s) => s.code) && !typed) bad.push('no code was written'); if (steps.some((s) => s.ask) && !right) bad.push('no answer was shown');
  return { ch: ch + 1, bad: [...new Set(bad)], pages, secs: Math.round((performance.now() - t0) / 1000), glerr: st().glerr };
};
