// Runs the page script of the overview page (OV-D19, OV-D65) as the shell against a minimal DOM stub with timers that
// the case advances, iframes and message events, for tests/test_checks.py.
// Usage: node shell_check.js <page script file> <cases json file>
// A case is {"hash": "", "stored": ["OV-I1"] or absent, "steps": [...]}. The page has the detail rows "OV-I1", "OV-I2"
// and "OV-I3". A step is one of {"advance": ms}, {"load": n} (the load event of the n-th iframe made, from 0),
// {"msg": n, "data": {...}} (a message from that iframe's window), {"msg": "other", "data": {...}} (a message from some
// other window), {"toggle": "OV-I2"}. Prints a JSON list with one result per case: the state after the script ran and
// after each step: the frames still in the page (index, src, class, height), the classes of the root element, the saved
// sessionStorage text, the reloads and the pending timers (ms left).
const fs = require('fs');
const vm = require('vm');

const script = fs.readFileSync(process.argv[2], 'utf8');
const cases = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));

const out = cases.map((c) => {
  const log = {reloads: 0};
  let now = 0;
  const timers = [];
  const made = [];
  const rows = ['OV-I1', 'OV-I2', 'OV-I3'].map((id) => ({
    id: 'cb-' + id, checked: false, classList: {contains: (k) => k === 'tog'},
    matches: (s) => s === 'input.tog', closest: () => ({id})}));
  const byId = {};
  rows.forEach((b) => { byId[b.id] = b; });
  const root = new Set();
  const rootClasses = {add: (k) => root.add(k), remove: (k) => root.delete(k), contains: (k) => root.has(k)};
  const element = (tag) => {
    const e = {tag, children: [], parentNode: null, style: {}, className: '', attrs: {}, listeners: {}, id: ''};
    e.appendChild = (k) => { k.parentNode = e; e.children.push(k); return k; };
    e.removeChild = (k) => { e.children = e.children.filter((x) => x !== k); k.parentNode = null; return k; };
    e.setAttribute = (n, v) => { e.attrs[n] = v; };
    e.addEventListener = (n, f) => { (e.listeners[n] = e.listeners[n] || []).push(f); };
    if (tag === 'iframe') { e.contentWindow = {frame: made.length}; made.push(e); }
    return e;
  };
  const table = {classList: {add() {}, remove() {}}};
  const body = element('body');
  const head = element('head');
  const winListeners = {};
  const docListeners = {};
  const doc = {
    getElementById: (id) => (id === 'overview' ? table : byId[id] || null),
    querySelectorAll: () => rows.filter((b) => b.checked),
    createElement: element, body, head,
    addEventListener: (n, f) => { (docListeners[n] = docListeners[n] || []).push(f); },
    documentElement: {scrollHeight: 100, scrollWidth: 100, clientWidth: 100, classList: rootClasses},
  };
  let stored = c.stored ? JSON.stringify(c.stored) : null;
  const win = {addEventListener: (n, f) => { (winListeners[n] = winListeners[n] || []).push(f); },
               parent: {postMessage: () => {}}};
  Object.defineProperty(win, 'sessionStorage', {get: () => ({
    getItem: () => stored, setItem: (k, v) => { stored = v; }})});
  const ctx = {
    window: win, document: doc, JSON, Array,
    location: {pathname: '/x/out.html', href: 'file:///x/out.html' + (c.hash || ''), hash: c.hash || '',
               reload: () => { log.reloads++; }},
    setTimeout: (f, ms) => { timers.push({at: now + ms, f, ms}); return timers.length; },
    clearTimeout: () => {},
  };
  vm.createContext(ctx);
  vm.runInContext(script, ctx);
  const snap = () => ({
    frames: made.map((f, i) => ({i, src: f.src, cls: f.className, height: f.style.height || '', attached: !!f.parentNode,
                                  scrolling: f.attrs.scrolling}))
      .filter((f) => f.attached),
    root: Array.from(root), stored, reloads: log.reloads,
    pending: timers.filter((t) => !t.done).map((t) => t.at - now).sort((a, b) => a - b),
    base: head.children.map((k) => k.target), box: body.children.map((k) => k.id),
  });
  const advance = (ms) => {
    const end = now + ms;
    for (;;) {
      const due = timers.filter((t) => !t.done && t.at <= end).sort((a, b) => a.at - b.at)[0];
      if (!due) break;
      due.done = true; now = due.at; due.f();
    }
    now = end;
  };
  const result = {start: snap(), steps: []};
  (c.steps || []).forEach((s) => {
    if (s.advance !== undefined) advance(s.advance);
    else if (s.load !== undefined) (made[s.load].listeners.load || []).forEach((f) => f({}));
    else if (s.msg !== undefined) {
      const source = s.msg === 'other' ? {frame: 'other'} : made[s.msg].contentWindow;
      (winListeners.message || []).forEach((f) => f({data: s.data, source}));
    } else if (s.toggle !== undefined) {
      byId['cb-' + s.toggle].checked = !byId['cb-' + s.toggle].checked;
      (docListeners.change || []).forEach((f) => f({target: byId['cb-' + s.toggle]}));
    }
    result.steps.push(snap());
  });
  return result;
});
process.stdout.write(JSON.stringify(out));
