// Runs the live overlay script of the overview page (OV-D63) against a minimal DOM stub, for tests/test_checks.py.
// Usage: node live_overlay_check.js <overlay script file> <cases json file>
// The cases file is a list of values for window.DQ_LIVE (any JSON, or {"$absent": true} for no DQ_LIVE at all). Prints
// a JSON list with one result per case: the marks of the page elements, the lines of the strip, the progress marks and
// the badges, as plain text.
const fs = require('fs');
const vm = require('vm');

const script = fs.readFileSync(process.argv[2], 'utf8');
const cases = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));

function stub(tag, text) {
  const e = {tag, className: '', title: '', children: [], parentNode: null, attrs: {}};
  // textContent as a browser has it: the own text, or the text of the children once there are some
  let own = text || '';
  Object.defineProperty(e, 'textContent', {get: () => (e.children.length ? e.children.map((c) => c.textContent).join('') : own),
                                           set: (v) => { own = String(v); }});
  e.setAttribute = (k, v) => { e.attrs[k] = String(v); };
  e.getAttribute = (k) => (k in e.attrs ? e.attrs[k] : null);
  const set = new Set();
  e.classList = {add: (c) => set.add(c), contains: (c) => set.has(c)};
  e.classes = () => Array.from(set).sort();
  Object.defineProperty(e, 'firstChild', {get: () => e.children[0] || null});
  e.appendChild = (c) => { c.parentNode = e; e.children.push(c); return c; };
  e.insertBefore = (c, ref) => { c.parentNode = e; e.children.splice(e.children.indexOf(ref), 0, c); return c; };
  e.closest = () => e.row || null;
  return e;
}

function page() {
  const body = stub('body');
  const table = body.appendChild(stub('table'));
  const anchors = ['OV-I53', 'OV-I52', 'TC-I1', 'P-C130'].map((t) => stub('a', t));
  // the page's own links to ids: where the strip's links must go (TC-I1 has none, the others one each)
  anchors[0].setAttribute('href', 'copies/design.html#OV-I53');
  anchors[1].setAttribute('href', 'copies/impl.html#OV-I52');
  anchors[3].setAttribute('href', 'changes/p-c130.html#P-C130');
  const ranks = ['P-C130', 'P-C99'].map((t) => {
    const td = stub('td'); const c = td.appendChild(stub('code', t)); return c;
  });
  const row = stub('tr'); const nameCell = row.appendChild(stub('td', 'Overview'));
  const prefixCode = stub('code', 'OV-'); prefixCode.row = row;
  const other = stub('code', 'XX-'); other.row = stub('tr'); other.row.appendChild(stub('td'));
  return {body, table, anchors, ranks, row, nameCell, prefixes: [prefixCode, other]};
}

const out = cases.map((live) => {
  const p = page();
  const doc = {
    getElementById: (id) => (id === 'overview' ? p.table : null),
    createElement: (tag) => stub(tag),
    querySelectorAll: (sel) => ({
      'a,code': p.anchors.concat(p.ranks),
      'a': p.anchors,
      'table.rank td:first-child code': p.ranks,
      'tr.sub td:nth-child(2) code': p.prefixes,
    })[sel] || [],
  };
  const win = {};
  if (!(live && live.$absent)) win.DQ_LIVE = live;
  let error = null;
  try { vm.runInNewContext(script, {window: win, document: doc}); } catch (x) { error = String(x); }
  const strip = p.body.children.find((c) => c.className.split(' ')[0] === 'lv');
  return {
    error,
    strip: strip ? strip.children.map((c) => ({
      cls: c.className, text: c.textContent, title: c.title,
      // every id element of the line: its text, tag, class, tooltip and href (null for plain text)
      ids: c.children.filter((x) => /^[A-Z]+-[A-Za-z]+\d+$/.test(x.textContent))
        .map((x) => ({text: x.textContent, tag: x.tag, cls: x.className, title: x.title, href: x.getAttribute('href')})),
      more: c.children.filter((x) => x.className === 'lv-more').map((x) => ({text: x.textContent, title: x.title})),
    })) : null,
    stripCls: strip ? strip.className : null,
    marks: p.anchors.map((a) => ({id: a.textContent, classes: a.classes(), title: a.title})),
    progress: p.ranks.map((c) => c.parentNode.children.slice(1).map((s) => s.textContent)),
    badges: p.nameCell.children.map((s) => s.textContent),
    otherBadges: p.prefixes[1].row.children[0].children.map((s) => s.textContent),
    exposed: typeof win.dqLiveModel,
  };
});
process.stdout.write(JSON.stringify(out));
