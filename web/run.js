// The player's own code runs here, in a worker of its own that the game can stop at any moment.
// JavaScript runs straight away. Python is Pyodide, fetched the first time it is chosen (and kept by the browser after that).
{ // everything in here is out of sight of the player's code
const hash = (s) => { let h = 2166136261; s = String(s); for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
const rng = (a) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const S = (r, n) => Math.floor(r() * n), word = (r, n = 5) => Array.from({ length: 1 + S(r, n) }, () => 'abcdefghij'[S(r, 10)]).join('');
const say = (m) => postMessage(JSON.stringify(m));

// ---------------------------------------------------------------- running JavaScript
class Oops extends Error { constructor(kind, text, line) { super(text); this.kind = kind; this.line = line; } }
/** what the code gave back, as plain data: a Map becomes an object, a Set a list */
const plain = (v, d = 0) => { if (v === undefined || v === null) return null; if (typeof v !== 'object') return typeof v === 'function' ? 'a function' : typeof v === 'bigint' ? Number(v) : v; if (d > 40) return '...'; if (Array.isArray(v) || ArrayBuffer.isView(v)) return Array.from(v, (x) => plain(x, d + 1)); if (v instanceof Set) return [...v].map((x) => plain(x, d + 1)); return Object.fromEntries((v instanceof Map ? [...v] : Object.entries(v)).map(([k, x]) => [k, plain(x, d + 1)])); };
/** the line of the player's code an error comes from: browsers put two lines of their own before it */
const lineOf = (e) => { const m = /, <anonymous>:(\d+):\d+|Function:(\d+):\d+/.exec(e?.stack ?? ''); const n = m ? +(m[1] ?? m[2]) - 2 : 0; return n > 0 ? n : null; };
/** browsers do not say where a SyntaxError in new Function is, but they do for a worker that fails to start */
const where = (code) => new Promise((ok) => { if (typeof Worker === 'undefined' || typeof Blob === 'undefined') return ok(null); let w; const end = (n) => { w?.terminate(); clearTimeout(t); ok(n); }, t = setTimeout(() => end(null), 700); try { w = new Worker(URL.createObjectURL(new Blob([code + '\n;throw 0;']))); w.onerror = (e) => { e.preventDefault?.(); end(/SyntaxError/.test(e.message) && e.lineno ? Math.min(e.lineno, code.split('\n').length) : null); }; } catch { end(null); } });
const js = {
  async load(code, api) {
    const name = api.cls ?? api.fn; let made;
    try { made = new Function('hash', `${code}\n;return typeof ${name} === 'undefined' ? undefined : ${name};`); } catch (e) { throw new Oops('SyntaxError', e.message, await where(code)); }
    try { made = made(hash); } catch (e) { throw new Oops(e?.name ?? 'Error', String(e?.message ?? e), lineOf(e)); }
    if (typeof made !== 'function') throw new Oops('missing', name); this.make = made; this.api = api;
  },
  one(c) {
    const api = this.api, make = this.make;
    try { if (api.fn) return { out: plain(make(...structuredClone(c.args))) }; } catch (e) { return { error: new Oops(e?.name ?? 'Error', String(e?.message ?? e), lineOf(e)) }; }
    const out = [], quiet = api.void ?? []; try { const o = new make(...structuredClone(c.init)); for (const [k, a] of c.ops) { if (typeof o[k] !== 'function') return { out, error: new Oops('method', k) }; const v = o[k](...structuredClone(a)); out.push(quiet.includes(k) ? null : plain(v)); } } catch (e) { return { out, error: new Oops(e?.name ?? 'Error', String(e?.message ?? e), lineOf(e)) }; } return { out };
  },
};

// ---------------------------------------------------------------- running Python
const PY = `
import json, copy, sys, math
import collections, heapq, bisect, itertools, functools, re, string, random, typing, dataclasses
def __hash(s):
    h = 2166136261
    for c in str(s):
        h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    return h
__lib = {}
for __m, __n in ((typing, ('Any', 'Dict', 'List', 'Optional', 'Set', 'Tuple', 'Union', 'Iterable', 'Iterator', 'Callable')), (collections, ('deque', 'defaultdict', 'OrderedDict', 'Counter', 'namedtuple')), (heapq, ('heappush', 'heappop', 'heapify', 'heappushpop', 'heapreplace')), (bisect, ('bisect_left', 'bisect_right', 'insort')), (functools, ('lru_cache', 'cache', 'reduce')), (math, ('ceil', 'floor', 'inf')), (dataclasses, ('dataclass',))):
    __lib.update({k: getattr(__m, k) for k in __n if hasattr(__m, k)})
__lib.update(json=json, copy=copy, sys=sys, math=math, collections=collections, heapq=heapq, bisect=bisect, itertools=itertools, functools=functools, re=re, string=string, random=random, typing=typing, hash=__hash)
__me = {}
def __plain(v, d=0):
    if v is None or isinstance(v, (bool, int, str)):
        return v
    if isinstance(v, float):
        return v if math.isfinite(v) else str(v)
    if d > 40:
        return '...'
    if isinstance(v, dict):
        return {str(k): __plain(x, d + 1) for k, x in v.items()}
    if isinstance(v, (list, tuple, set, frozenset, collections.deque, range, bytes, bytearray, map, filter, zip)) or hasattr(v, '__next__') or type(v).__name__ in ('dict_keys', 'dict_values', 'dict_items'):
        return [__plain(x, d + 1) for x in v]
    return repr(v)
def __fail(e, **more):
    line, tb = None, e.__traceback__
    while tb:
        if tb.tb_frame.f_code.co_filename == 'your code':
            line = tb.tb_lineno
        tb = tb.tb_next
    if isinstance(e, SyntaxError) and e.filename == 'your code':
        line = e.lineno
    text = e.msg if isinstance(e, SyntaxError) else str(e)
    return json.dumps(dict(more, error=dict(kind=type(e).__name__, text=text, line=line)))
def __load(code, api):
    code, api = json.loads(code), json.loads(api)
    name = api.get('cls') or api['fn']
    space = dict(__lib, __name__='player')
    space.pop(name, None)
    try:
        exec(compile(code, 'your code', 'exec'), space)
    except BaseException as e:
        return __fail(e)
    if not callable(space.get(name)):
        return json.dumps(dict(error=dict(kind='missing', text=name, line=None)))
    __me.update(make=space[name], api=api)
    return '{}'
def __one(c):
    c, make, out, quiet = json.loads(c), __me['make'], [], __me['api'].get('void', [])
    try:
        if __me['api'].get('fn'):
            return json.dumps(dict(out=__plain(make(*c['args']))))
        o = make(*c['init'])
        for op in c['ops']:
            f = getattr(o, op[0], None)
            if not callable(f):
                return json.dumps(dict(out=out, error=dict(kind='method', text=op[0], line=None)))
            v = f(*op[1])
            out.append(None if op[0] in quiet else __plain(v))
        return json.dumps(dict(out=out))
    except BaseException as e:
        return __fail(e, out=out)
    finally:
        sys.stdout.flush()
`;
const HOMES = ['https://cdn.jsdelivr.net/pyodide/v0.28.3/full/', 'https://unpkg.com/pyodide@0.28.3/']; let ready = null, live = null;
const python = () => (ready ??= (async () => { let last; for (const at of HOMES) try { importScripts(at + 'pyodide.js'); const p = await loadPyodide({ indexURL: at }); p.runPython(PY); return p; } catch (e) { last = e; } ready = null; throw new Oops('offline', String(last?.message ?? last)); })());
const oops = (e) => new Oops(e.kind, e.text, e.line);
const py = {
  load(code, api) { const r = JSON.parse(live.globals.get('__load')(JSON.stringify(code), JSON.stringify(api))); if (r.error) throw oops(r.error); },
  one(c) { const r = JSON.parse(live.globals.get('__one')(JSON.stringify(c))); if (r.error) r.error = oops(r.error); return r; },
};

// ---------------------------------------------------------------- the tests
const same = (a, b) => { if (b && typeof b === 'object' && !Array.isArray(b) && 'max' in b && 'min' in b) return typeof a === 'number' && a >= b.min && a <= b.max; if (typeof a === 'number' && typeof b === 'number') return Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b)); if (a === b || (a == null && b == null)) return true; if (typeof a !== 'object' || typeof b !== 'object' || !a || !b || Array.isArray(a) !== Array.isArray(b)) return false; const x = Object.keys(a), y = Object.keys(b); return x.length === y.length && x.every((k) => k in b && same(a[k], b[k])); };
/** all cases of a challenge: the ones written by hand, and more made here with answers from the reference */
const held = {}, all = (c) => (held[c.id] ??= (() => { const extra = c.genjs ? new Function('S', 'word', 'hash', 'return ' + c.genjs)(S, word, hash)(rng(hash(c.id))) : [], make = new Function('hash', `${c.js}\n;return ${c.api.cls ?? c.api.fn};`)(hash), quiet = c.api.void ?? []; for (const x of extra) if (c.api.fn) x.out = plain(make(...structuredClone(x.args))); else { const o = new make(...structuredClone(x.init)); x.ops = x.ops.map(([m, a, w]) => { const r = plain(o[m](...structuredClone(a))); return quiet.includes(m) ? [m, a] : [m, a, w ?? r]; }); } return [...c.cases, ...extra]; })());
/** a value the way the chosen language writes it */
const lit = (v, l, max = 160) => { const f = (v) => v === null || v === undefined ? (l === 'py' ? 'None' : 'null') : typeof v === 'boolean' ? (l === 'py' ? (v ? 'True' : 'False') : String(v)) : typeof v === 'string' ? JSON.stringify(v) : typeof v !== 'object' ? String(v) : Array.isArray(v) ? '[' + (v.length > 60 ? [...v.slice(0, 50).map(f), `... ${v.length - 50} more`] : v.map(f)).join(', ') + ']' : 'min' in v && 'max' in v ? `${v.min} to ${v.max}` : '{' + Object.entries(v).map(([k, x]) => `${JSON.stringify(k)}: ${f(x)}`).join(', ') + '}'; const s = f(v); return s.length > max ? s.slice(0, max - 3) + '...' : s; };
const own = (c) => /^[A-Z]+$/.test(c.api.cls) ? c.api.cls.toLowerCase() : c.api.cls[0].toLowerCase() + c.api.cls.slice(1), many = (n) => n.toLocaleString('en');
/** how big a test is, for the message when it takes too long */
const size = (c, x) => { if (x.ops) return `${many(x.ops.length)} calls`; let i = -1, n = 0; x.args.forEach((a, k) => { if (Array.isArray(a) && a.length > n) { n = a.length; i = k; } }); return i < 0 ? '' : `${many(n)} items in \`${c.api.args[i]}\``; };
/** one test, ready to be shown: what went in, what came out, what should have */
const view = (c, x, i, r, l, logs) => {
  const v = { i, logs }; if (r.error) v.error = true;
  if (c.api.fn) { v.args = c.api.args.map((n, k) => [n, lit(x.args[k], l, 300)]); v.want = lit(x.out, l, 300); if (!r.error) v.got = lit(r.out, l, 300); v.ok = !r.error && same(r.out, x.out ?? null); return v; }
  const bad = x.ops.findIndex((o, k) => k >= r.out.length || (o.length > 2 && !same(r.out[k], o[2]))), end = bad < 0 ? x.ops.length : bad + 1, from = Math.max(0, end - 12); v.ok = bad < 0;
  v.lines = [[`${own(c)} = ${l === 'py' ? '' : 'new '}${c.api.cls}(${x.init.map((a) => lit(a, l, 90)).join(', ')})`]]; if (from) v.lines.push([`... ${many(from)} more calls`, null, 'dim']);
  for (let k = from; k < end; k++) { const o = x.ops[k], t = `${own(c)}.${o[0]}(${o[1].map((a) => lit(a, l, 70)).join(', ')})`; v.lines.push(k === bad ? [t, k < r.out.length ? lit(r.out[k], l) : null, 'bad'] : [t, o.length > 2 ? lit(r.out[k], l) : null]); }
  if (bad >= 0 && x.ops[bad].length > 2) v.want = lit(x.ops[bad][2], l); return v;
};
/** the most likely reason, in plain words */
const tip = (c, l, all, r, x) => {
  const code = all.replace(/\/\*[^]*?\*\/|(\/\/|#).*/g, ''), P = l === 'py', me = P ? 'self' : 'this', e = r.error;
  if (e) {
    const t = e.message, name = /'(\w+)'|^(\w+) is not defined|^(?:Can't find variable: )(\w+)/.exec(t)?.slice(1).find(Boolean);
    if ((e.kind === 'NameError' || e.kind === 'ReferenceError') && name) return name === me ? `Every method needs \`self\` as its first parameter.` : new RegExp(`\\b${me}\\.${name}\\b`).test(code) || c.api.init?.includes(name) || (c.api.m && name in c.api.m) ? `Did you mean \`${me}.${name}\`?` : `Nothing is called \`${name}\` here. Check the spelling, or give it a value first.`;
    if (e.kind === 'IndentationError' || e.kind === 'TabError') return 'Check the spaces at the start of this line. Lines that belong together start at the same place.'; if (e.kind === 'SyntaxError') return P ? 'Look for a missing `:`, bracket or quote on this line or the one before.' : 'Look for a missing bracket or quote on this line or the one before.';
    if (/maximum recursion|Maximum call stack|too much recursion/.test(t)) return 'A function calls itself without end. When should it stop?'; if (e.kind === 'KeyError') return 'This key is not in the dict. `d.get(key)` gives `None` instead of an error.'; if (e.kind === 'IndexError') return 'You are reading past the end of a list. Is it empty, or is the position too large?';
    if (/NoneType/.test(t)) return 'Something is `None` here. Did a function forget to `return`, or is a key missing?'; if (/of undefined|of null|is undefined|is null|undefined is not|null is not/.test(t)) return 'Something is `undefined` or `null` here. Perhaps a key or position that does not exist.'; if (/takes \d+ positional argument/.test(t)) return 'Every method needs `self` as its first parameter.'; if (/constant variable/.test(t)) return 'A `const` cannot change. Use `let`.'; if (e.kind === 'ZeroDivisionError') return 'What if there is nothing to divide by yet?'; return '';
  }
  const k = c.api.fn ? 0 : x.ops.findIndex((o, j) => o.length > 2 && !same(r.out[j], o[2])), a = c.api.fn ? r.out : r.out[k], b = c.api.fn ? x.out : x.ops[k][2];
  if (a === null && b !== null) return (P ? /\breturn\b/ : /\breturn\b|=>/).test(code) ? 'Nothing came back here. Does every way through your code end with a `return`?' : 'Your code does not return anything yet. Use `return`.'; if (Number.isNaN(a)) return 'NaN means: a calculation with something that is not a number.'; if (typeof a === 'string' && typeof b === 'number' && a.trim() !== '' && +a === b) return 'The value is right, but it is a text. A number is expected.'; if (typeof a === 'number' && typeof b === 'string' && String(a) === b) return 'The value is right, but it is a number. A text is expected.';
  if (typeof a === 'boolean' && typeof b === 'number') return 'A number is expected, not true or false.'; if (typeof b === 'number' && Number.isInteger(b) && typeof a === 'number' && !Number.isInteger(a) && Math.abs(a - b) < 1) return 'A whole number is expected. Which way do you have to round?';
  if (Array.isArray(a) && Array.isArray(b)) { const s = (q) => JSON.stringify([...q].map((y) => JSON.stringify(y)).sort()); if (a.length === b.length && s(a) === s(b)) return 'These are the right items, in the wrong order.'; if (a.length === b.length + 1 && same(a.slice(0, -1), b)) return 'There is one too many at the end.'; if (a.length + 1 === b.length && same(a, b.slice(0, -1))) return 'The last one is missing.'; } return '';
};
const words = (e, c, l) => { return e.kind === 'missing' ? `There is no ${c.api.cls ? 'class' : 'function'} \`${e.message}\` in your code. Keep its name.` : e.kind === 'method' ? `Your class has no method \`${e.message}\` yet.` : e.kind === 'offline' ? 'Python could not be loaded. Check your connection and run it again.' : `${e.kind}: ${e.message}`; };
/** traffic for the player's balancer, shaped by the servers that really stand on the map */
const traffic = (id, s) => {
  const names = s.map((q) => q[0]), n = 400; if (id === 'smooth') return { init: [s.map((q) => [q[0], Math.max(1, Math.round(q[1]))])], ops: Array.from({ length: n }, () => ['next', []]) };
  if (id === 'ring') return { init: [], ops: [...names.map((q) => ['add', [q, Array.from({ length: 120 }, (_, i) => hash(q + '#' + i))]]), ...Array.from({ length: n }, (_, i) => ['find', [hash('user' + i)]])] }; if (id !== 'least') return { init: [names], ops: Array.from({ length: n }, () => ['next', []]) };
  const total = s.reduce((a, q) => a + q[1], 0), open = names.map(() => 0), ops = []; for (let i = 0; i < n; i++) { ops.push(['acquire', []]); open[open.indexOf(Math.min(...open))]++; let k = 0, x = ((i * .618) % 1) * total; while (k < s.length - 1 && (x -= s[k][1]) > 0) k++; if (open[k] > 0) { open[k]--; ops.push(['release', [names[k]]]); } } return { init: [names], ops };
};
const reads = () => { const r = rng(9), ops = []; for (let i = 0; i < 6000; i++) { const k = 'k' + Math.floor(r() ** 3 * 1200); ops.push(['get', [k]], ['put', [k, i]]); } return { init: [200], ops }; };

onmessage = async ({ data }) => {
  const { id, what, lang, code, c, s } = JSON.parse(data); let logs = []; const note = (t) => logs.length < 30 && logs.push(String(t).slice(0, 400)), P = lang === 'py', run = P ? py : js;
  for (const k of ['log', 'info', 'warn', 'error', 'debug']) console[k] = (...a) => note(a.map((x) => (typeof x === 'string' ? x : lit(plain(x), 'js', 300))).join(' '));
  try {
    if (P) { if (!live) { say({ id, state: 'loading' }); live = await python(); } live.setStdout({ batched: note }); live.setStderr({ batched: note }); } say({ id, state: 'ready' }); if (what === 'warm') return;
    if (what !== 'test') { await run.load(code, c.api); const r = run.one(what === 'shares' ? traffic(c.id, s) : reads()); if (r.error) throw r.error; if (what === 'hit') { let h = 0; for (let i = 0; i < r.out.length; i += 2) if (r.out[i] !== null) h++; return say({ id, state: 'done', hit: h / 6000 }); } const got = s.map((q) => r.out.filter((x) => x === q[0]).length), n = got.reduce((a, b) => a + b, 0); return say({ id, state: 'done', shares: n ? got.map((g) => g / n) : null }); }
    const cases = all(c), total = cases.length; let first = -1, pass = 0, ms = 0, told = 0, t = '', error = null; const views = [];
    try { await run.load(code, c.api); } catch (e) { return say({ id, state: 'done', total, pass, views, logs, ms, error: words(e, c, lang), line: e.line, tip: tip(c, lang, code, { error: e }) }); }
    for (let i = 0; i < total; i++) {
      const x = cases[i], big = size(c, x); if (i < 6 || performance.now() - told > 50) { told = performance.now(); say({ id, state: 'at', i, size: /\d,/.test(big) ? big : '' }); }
      logs = []; const from = performance.now(), r = run.one(x); ms += performance.now() - from; const hand = i < c.cases.length, v = hand || first < 0 ? view(c, x, i, r, lang, logs) : null, ok = v ? v.ok : !r.error && (c.api.fn ? same(r.out, x.out ?? null) : x.ops.every((o, k) => o.length < 3 || same(r.out[k], o[2])));
      if (ok) pass++; else if (first < 0) { first = i; t = tip(c, lang, code, r, x); error = r.error ?? null; } if (v && (hand || !ok)) views.push(v); if (r.error && i >= c.cases.length - 1) break;
    }
    say({ id, state: 'done', total, pass, first, views, ms, tip: t, ...(error ? { error: words(error, c, lang), line: error.line } : {}) });
  } catch (e) { if (P && !(e instanceof Oops)) { ready = live = null; } say({ id, state: 'done', total: 0, pass: 0, views: [], logs, error: e instanceof Oops ? words(e, c ?? { api: {} }, lang) : String(e?.message ?? e), tip: '' }); }
};
}
