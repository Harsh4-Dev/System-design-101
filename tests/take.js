// Story mode and a player who interrupts it: pause, go on, do a step alone, answer wrongly, open and close things, and keep the own code.
window.take = async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms)), st = () => JSON.parse(ink('state')), $ = (q) => document.querySelector(q), bad = [], until = async (f, ms = 40000) => { const t = performance.now(); while (performance.now() - t < ms) { if (f()) return true; await wait(20); } return false; };
  const live = () => $('#ui').classList.contains('telling'), at = async (c, i) => { ink('speed 1'); ink(`begin ${c} ${i}`); await until(() => st().ch === c && st().i === i && $('#voice p')); await wait(200); }, ok = (x, m) => { if (!x) bad.push(m); }, key = (k) => { for (const t of ['keydown', 'keyup']) document.body.dispatchEvent(new KeyboardEvent(t, { key: k, bubbles: true })); };
  // pause holds everything still, and going on picks up the same sentence
  await at(0, 2); if (live()) $('#tell').click(); ok(!live(), 'did not stop'); $('#tell').click(); ok(live(), 'did not start'); await until(() => $('.told > .was')); $('#tell').click(); const n = document.querySelectorAll('.told > .was').length; ink('speed 20'); await wait(700); ink('speed 1'); ok(st().i === 2 && document.querySelectorAll('.told > .was').length === n, 'pause does not hold'); $('#tell').click(); await until(() => document.querySelectorAll('.told > .was').length > n); ok(document.querySelectorAll('.told > .was').length > n, 'does not go on after a pause');
  document.activeElement?.blur(); key(' '); await wait(60); ok(!live(), 'the space bar does not pause'); key(' '); await wait(60); ok(live(), 'the space bar does not go on');
  // the next button moves on, and the story goes on there
  $('#voice button.next').click(); await until(() => st().i === 3); ok(await until(() => $('.told > .on')), 'silent after the next button');
  // a step done alone: the story waits, then goes on by itself
  await at(0, 7); $('#dock button').click(); await wait(80); ok(!live(), 'the story talks on while the player builds'); ink('speed 10'); await wait(900); ink('speed 1'); ok(st().i === 7, 'the story did the work of the player'); ink('solve'); ok(await until(() => st().i === 8), 'the own work did not count'); ok(await until(live, 40000), 'the story does not come back after the own work');
  // a wrong answer first
  await at(0, 16); $('.choices [data-a="1"]').click(); await wait(100); ok(st().i === 16 && !$('.choices .right'), 'a wrong answer counted'); $('.choices [data-a="0"]').click(); ok(await until(() => $('.why .on')), 'the reason is not read'); ink('speed 12'); ok(await until(() => st().i === 17), 'no way on after the answer');
  // a page opened by hand is read too, and closing it goes back to the story
  await at(0, 3); $('#voice [data-do="open"]').click(); ok(await until(() => $('#inside .told > .on')), 'the page is not read'); ink('speed 12'); ok(await until(() => st().i === 4 || st().mode === 'Play'), 'the page does not end');
  // the story writes on the desk, the player's own code stays
  await at(0, 5); if (live()) $('#tell').click(); $('#voice [data-do="code"]').click(); await until(() => $('#desk textarea')); let a = $('#desk textarea'); a.value = 'function checksum(bytes) { return 7; }'; a.dispatchEvent(new Event('input', { bubbles: true })); $('[data-do="d-close"]').click(); await wait(400); await at(0, 5); if (!live()) $('#tell').click(); ink('speed 12'); ok(await until(() => ($('#desk textarea')?.value.length ?? 0) > 60, 60000), 'the story does not write'); ok(await until(() => $('#desk .verdict.good'), 60000), 'the code of the story does not pass'); ok(await until(() => st().i === 6), 'the story does not leave the desk');
  ink('speed 1'); if (live()) $('#tell').click(); await at(0, 5); $('#voice [data-do="code"]').click(); await until(() => $('#desk textarea')); ok($('#desk textarea').value.includes('return 7'), 'the own code is lost'); $('[data-do="d-close"]').click(); await wait(400);
  // closed in the middle of the writing
  if (!live()) $('#tell').click(); await at(0, 5); ink('speed 12'); await until(() => ($('#desk textarea')?.value.length ?? 0) > 20, 60000); ink('speed 1'); $('[data-do="d-close"]').click(); ok(await until(() => st().i === 6), 'stuck after closing the desk'); ok(await until(() => $('.told > .on')), 'silent after closing the desk');
  // another chapter, and the voice button
  await at(2, 3); ok(await until(() => $('.told > .on')), 'silent in another chapter'); const s = $('#sound').getAttribute('aria-label'); $('#sound').click(); ok($('#sound').getAttribute('aria-label') !== s, 'the voice button does nothing'); $('#sound').click(); const f = ink('forced'); ok(!f, 'forced ' + f);
  return { take: 'over', bad, glerr: st().glerr };
};
