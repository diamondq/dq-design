// Runs the page script of the overview page (OV-D19, OV-D65) against a minimal DOM stub, for tests/test_checks.py.
// Usage: node frame_check.js <page script file> <cases json file>
// A case is {"hash": "#frame&open=a,b", "toggle": ["c"]} (the hash of the URL; the ids of the detail rows whose box is
// toggled after the load, or absent). The page has the detail rows "OV-I1", "OV-I2" and "OV-I3". Prints a JSON list with
// one result per case: the timers set (ms), the sessionStorage reads and writes, the reloads, the ids checked after the
// load, the messages posted to the parent (with their target origin) and the ids checked after the toggles.
const fs = require('fs');
const vm = require('vm');

const script = fs.readFileSync(process.argv[2], 'utf8');
const cases = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));

const out = cases.map((c) => {
  const log = {timers: [], storage: 0, reloads: 0, messages: [], heads: [], listeners: {}};
  const rows = ['OV-I1', 'OV-I2', 'OV-I3'].map((id) => {
    const box = {id: 'cb-' + id, checked: false, classList: {contains: (k) => k === 'tog'},
                 matches: (s) => s === 'input.tog', closest: () => ({id})};
    return box;
  });
  const byId = {};
  rows.forEach((b) => { byId[b.id] = b; });
  const table = {classList: {add() {}, remove() {}}};
  const doc = {
    getElementById: (id) => (id === 'overview' ? table : byId[id] || null),
    querySelectorAll: () => rows.filter((b) => b.checked),
    addEventListener: (n, f) => { (log.listeners[n] = log.listeners[n] || []).push(f); },
    documentElement: {scrollHeight: 1234, scrollWidth: 100, clientWidth: 100},
    createElement: (tag) => ({tag}), head: {appendChild: (e) => { log.heads.push(e.tag + ':' + e.target); }},
  };
  const win = {
    addEventListener: (n, f) => { (log.listeners['w:' + n] = log.listeners['w:' + n] || []).push(f); },
    parent: {postMessage: (m, o) => log.messages.push({m: JSON.parse(JSON.stringify(m)), origin: o})},
  };
  Object.defineProperty(win, 'sessionStorage', {get: () => {
    log.storage++;
    return {getItem: () => '["OV-I3"]', setItem: () => { log.storage++; }};
  }});
  const ctx = {
    window: win, document: doc, location: {pathname: '/x/out.html', hash: c.hash, reload: () => { log.reloads++; }},
    setTimeout: (f, ms) => { log.timers.push(ms); }, JSON,
  };
  vm.createContext(ctx);
  vm.runInContext(script, ctx);
  const checked = () => rows.filter((b) => b.checked).map((b) => b.id.slice(3));
  const result = {checkedAfterLoad: checked()};
  (log.listeners['w:load'] || []).forEach((f) => f());
  (c.toggle || []).forEach((id) => {
    byId['cb-' + id].checked = !byId['cb-' + id].checked;
    (log.listeners.change || []).forEach((f) => f({target: byId['cb-' + id]}));
  });
  result.checkedAfterToggle = checked();
  result.timers = log.timers; result.storage = log.storage; result.reloads = log.reloads;
  result.messages = log.messages; result.heads = log.heads;  // heads: what the page put in its head (a frame: the base)
  return result;
});
process.stdout.write(JSON.stringify(out));
