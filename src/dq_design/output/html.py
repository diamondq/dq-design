# Copyright 2026 DiamondQ Consulting Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""HTML overview page, deferred-item pages and heat map rendering."""
import html
import json
import os
import time
import urllib.parse
import urllib.request
from collections import OrderedDict

from .. import package_version, timing
from ..model.build import DEFERRED_PAGES, LIVE_CHANGE, blocker_kind, percent
from ..model.docs import blockers
from ..model.ready import live_items, spawned_cell
from . import COLUMNS, LABEL_MEANS, N_COLS, change_description, change_status_cell, copies, days_ago, has_own_changes, heat_color, live_changes, pct_text, revisitable_ids
from . import icon as icon_out
from .foreign import links as foreign_links

# Which fields get a colour when non-zero (a zero cell is never highlighted). The three that wait on
# a person get a light yellow background; a blocked implementation item gets red text.
ATTENTION = {"c_open": "hl", "c_accepted": "hl", "q_todo": "hl", "d_proposed": "hl", "r_todo": "hl", "i_blocked": "bad"}

CSS = """
body{font:14px/1.45 system-ui,sans-serif;margin:1.5rem 0;padding:0 1rem;color:#1b1f24}
h1{margin:.2rem 0}h2{margin:2rem 0 .4rem;font-size:1.1rem}.sub{color:#59636e;margin-bottom:1.2rem}
.leg,h2+.mute,table.rank{max-width:78rem}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{padding:.25rem .35rem;border-bottom:1px solid #e3e6ea;text-align:right;white-space:nowrap}
th{font-weight:600;background:#f6f8fa;position:sticky;top:0}
td:first-child,th:first-child,td.name,th.name{text-align:left}
td.name{white-space:normal;min-width:11rem}
th.grp{text-align:center;border-left:2px solid #8c959f;border-bottom:3px solid #8c959f}
th.grp.g1{background:#dbe7f5;border-bottom-color:#4a7bb5}
th.grp.g2{background:#e0f0e3;border-bottom-color:#4a9a5c}
th.grp.g3{background:#f6ead6;border-bottom-color:#b9822f}
th.grp.g4{background:#ece0f3;border-bottom-color:#8a5aa8}
th.grp.g5{background:#f3e3e3;border-bottom-color:#a85a5a}
th .short{display:none}#overview.narrow th .full{display:none}#overview.narrow th .short{display:inline}
#overview.narrow th[title]{cursor:help}
td.g,th.g{border-left:2px solid #8c959f}
td.c,th.c{text-align:center}tr.root td.c:not(.z),tr.layer td.c:not(.z){text-indent:-1.2rem}
tr.root td{font-weight:700;background:#eef2f6;border-top:2px solid #59636e}
tr.layer td{font-weight:600;background:#f6f8fa}
tr.sub td.name{padding-left:1.8rem;font-weight:400}
.z{color:#b8bec6}.bad{color:#cf222e;font-weight:600}.mute{color:#59636e}
tr.sub td.hl{background:#fff8c5;color:#7d4e00;font-weight:600}
.stale{color:#9a6700;font-weight:600}
.ok{color:#1a7f37}
.bar{display:inline-block;width:4rem;height:.55rem;background:#e3e6ea;border-radius:3px;vertical-align:middle;overflow:hidden}
.bar i{display:block;height:100%;background:#2da44e}
.pct{display:inline-block;width:2.6rem;text-align:right;color:#59636e}
code{color:#59636e;font-size:12px}a{color:#0969da;text-decoration:none}a:hover{text-decoration:underline}
tr.notstarted td.name a{opacity:.8}
.leg{margin-top:1rem;color:#59636e;font-size:13px}
label.tog{color:#0969da;text-decoration:underline dotted;cursor:pointer}
tr.detail{display:none}tr.detail:has(input.tog:checked){display:table-row}
@media (scripting:none){a.pg{pointer-events:none;color:inherit;text-decoration:none}}
@media (scripting:none) and (max-width:1000px){#overview th .full{display:none}#overview th .short{display:inline}}
tr.detail td{text-align:left;white-space:normal;background:#fff5f5;padding:.4rem 1.8rem}
tr.detail ul{margin:0;padding-left:1.2rem}
table.rank td.l,table.rank th.l{text-align:left;white-space:normal}
.hm .grp{border:1px solid #8c959f;border-radius:6px;padding:.4rem .5rem;margin:.4rem 0}
.hm .grp>.t{font-weight:600;margin-bottom:.3rem}
.hm .kids{display:flex;flex-wrap:wrap;gap:.4rem}
.hm .node{border:1px solid #8c959f;border-radius:4px;padding:.3rem .6rem;min-width:7.5rem}
.hm .node span,.hm .t span{color:#1b1f24;opacity:.75;font-weight:400}
.key{display:inline-block;width:1rem;height:.8rem;vertical-align:middle;border:1px solid #8c959f}
"""

# OV-D63: the live overlay of the overview page only. Its colours are the page's (which has one scheme).
LIVE_CSS = """
.lv{max-width:78rem;margin:0 0 1rem;border:1px solid #d0d7de;border-radius:6px;padding:.4rem .6rem;background:#f6f8fa}
.lv.lv-busy{border-left:4px solid #74c69d}
.lv-fresh{color:#59636e;font-size:12px}.lv-run{margin-top:.2rem}.lv-idle{opacity:.5}
.lv-started{background:#d8f3dc;border:1px solid #74c69d;border-radius:3px;font-weight:600}
.lv-done{text-decoration:line-through}.lv-ended,.lv-aborted{opacity:.5}
.lv-stale,a.lv-stale,code.lv-stale{color:#8c959f!important;background:none}
.lv-prog{color:#0969da;font-size:12px;margin-left:.4rem}
.lv-badge{margin-left:.4rem;font-size:11px;background:#ddf4ff;color:#0969da;border-radius:8px;padding:0 .4rem}
"""

# OV-D63: reads `window.DQ_LIVE` (live-status.js, written by the commands of TC-D127) and draws the overlay. It changes no
# status word and no count, takes the file as data (text only goes in through textContent, never innerHTML), and does
# nothing for a missing or malformed file. `model` is the pure part (file to marks); `__STALE__` is `[live] stale_minutes`.
LIVE_JS = r"""(function(){
var STALE=__STALE__,ITEMS=__ITEMS__,OK={reserved:1,started:1,done:1,ended:1,aborted:1},own=Object.prototype.hasOwnProperty;
function s(v){return v==null?'':String(v);}
function ms(v){var n=Date.parse(s(v));return isNaN(n)?null:n;}
function age(sec){return sec<90?sec+' s':sec<5400?Math.round(sec/60)+' min':Math.round(sec/3600)+' h';}
function model(live,now,stale){
 if(!live||typeof live!=='object'||live.format!==1||!live.entries||typeof live.entries!=='object')return null;
 var o={fresh:null,marks:{},groups:[],reserved:[],busy:0,prefix:{},target:{}},by={},gl=[],rs=[],u=ms(live.updated),lv={};
 // OV-D67: the items of a target (ids and the done ones, from the page), raised by the items whose entry says done
 function cnt(tg){
  if(!own.call(ITEMS,tg)||!ITEMS[tg]||!ITEMS[tg].ids)return null;
  var ids=ITEMS[tg].ids,dn={},n=0,L=own.call(lv,tg)?lv[tg]:{};
  (ITEMS[tg].done||[]).forEach(function(i){dn[i]=1;});
  ids.forEach(function(i){if(own.call(L,i)&&L[i]==='done')dn[i]=1;});
  ids.forEach(function(i){if(own.call(dn,i))n++;});
  return {done:n,total:ids.length};
 }
 if(u!==null)o.fresh=Math.max(0,Math.round((now-u)/1000));
 Object.keys(live.entries).forEach(function(id){
  var e=live.entries[id];
  if(!e||typeof e!=='object'||!own.call(OK,e.state))return;
  var up=ms(e.updated),sn=ms(e.since),old=up!==null&&now-up>stale*60000,tg=s(e.target);
  var mins=up===null?0:Math.floor((now-up)/60000);
  o.marks[id]={state:e.state,stale:old,tip:id+': '+e.state+', worktree '+s(e.worktree)+', branch '+s(e.branch)+
   (up===null?'':', '+age(Math.round((now-up)/1000))+' ago')+(old?' (no news for '+mins+' min)':'')};
  var m=/^(.*-)[A-Za-z]+\d+$/.exec(id);
  if(e.state==='started'&&m)o.prefix[m[1]]=(o.prefix[m[1]]||0)+1;
  if(tg){(own.call(lv,tg)?lv[tg]:(lv[tg]={}))[id]=e.state;}
  if((e.state==='started'||e.state==='done')&&tg){
   var t=o.target[tg]||(o.target[tg]={done:0,total:0});t.total++;if(e.state==='done')t.done++;}
  if(e.state==='reserved'){if(up!==null&&!old)rs.push({id:id,up:up});return;}
  if(!tg){if(e.state==='started')o.busy++;return;}
  var k=s(e.holder)+'\u0001'+s(e.branch),g=by[k];
  if(!g){g=by[k]={holder:s(e.holder),branch:s(e.branch),list:[]};gl.push(g);}
  g.list.push({id:id,state:e.state,target:tg,since:sn,up:up,wt:s(e.worktree)});
 });
 rs.sort(function(a,b){return b.up-a.up;});
 o.reserved=rs.map(function(x){return x.id;});
 gl.forEach(function(g){
  var bt=Object.create(null),ord=[],last=null,newest=null,wts=[];
  g.list.forEach(function(x){
   var b=bt[x.target];
   if(!b){b=bt[x.target]={t:x.target,items:[],self:null,all:[],up:null};ord.push(b);}
   if(x.id===x.target)b.self=x;else b.items.push(x);
   b.all.push(x);
   if(x.up!==null){if(b.up===null||x.up>b.up)b.up=x.up;if(last===null||x.up>=last){last=x.up;newest=x;}}
   if(x.wt&&wts.indexOf(x.wt)<0)wts.push(x.wt);
  });
  ord.forEach(function(b){
   if(!b.items.length&&b.self)b.items=[b.self];
   b.started=b.items.filter(function(x){return x.state==='started';}).map(function(x){return x.id;}).sort();
  });
  ord.sort(function(a,b){return (b.up||0)-(a.up||0);});
  var shown=ord.filter(function(b){return b.started.length>0;});
  g.busy=shown.length>0;
  g.word='';
  if(!g.busy){
   shown=ord.slice(0,1);
   var ns=newest?newest.state:'';
   g.word=ns==='ended'||ns==='aborted'?ns:'no implementation item in progress';
  }
  g.shown=shown;g.last=last;g.wts=wts;g.since=null;g.done=0;g.total=0;
  shown.forEach(function(b){
   b.all.forEach(function(x){if(x.since!==null&&(g.since===null||x.since<g.since))g.since=x.since;});
   var c=cnt(b.t);
   if(c){g.done+=c.done;g.total+=c.total;}
   else b.items.forEach(function(x){if(x.state==='done'){g.done++;g.total++;}else if(x.state==='started')g.total++;});
   if(g.busy)o.busy+=b.started.length;
  });
  g.stale=last!==null&&now-last>stale*60000;
  g.mins=last===null?0:Math.floor((now-last)/60000);
  if(!g.busy&&g.stale)return;
  o.groups.push(g);
 });
 Object.keys(o.target).forEach(function(k){var c=cnt(k);if(c)o.target[k]=c;});
 o.groups.sort(function(a,b){return (b.busy?1:0)-(a.busy?1:0)||(b.last||0)-(a.last||0);});
 return o;
}
function el(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e;}
function draw(o,now){
 var tbl=document.getElementById('overview'),box=el('div','lv'+(o.busy?' lv-busy':'')),href={};
 Array.prototype.forEach.call(document.querySelectorAll('a'),function(e){
  var k=s(e.textContent).trim(),h=e.getAttribute&&e.getAttribute('href');
  if(h&&!own.call(href,k))href[k]=h;
 });
 function idEl(id){
  var m=own.call(o.marks,id)?o.marks[id]:null,h=own.call(href,id)?href[id]:null,e=el(h?'a':'span',null,id);
  if(h)e.setAttribute('href',h);
  if(m){e.className='lv-'+m.state+(m.stale?' lv-stale':'');e.title=m.tip;}
  return e;
 }
 function line(cls,parts){
  var d=el('div','lv-run'+(cls?' '+cls:''));
  parts.forEach(function(p){d.appendChild(typeof p==='string'?el('span',null,p):p);});
  box.appendChild(d);return d;
 }
 var n=o.busy;
 if(o.fresh!==null)box.appendChild(el('div','lv-fresh','live data from '+o.fresh+' s ago · '+
  (n?n+(n===1?' implementation item':' implementation items')+' in progress':'nothing in progress')));
 o.groups.forEach(function(g){
  var p=[g.busy?'▶ in progress: ':g.word+': '];
  g.shown.forEach(function(b,i){
   if(i)p.push('; ');
   p.push(idEl(b.t));
   if(g.busy&&!(b.started.length===1&&b.started[0]===b.t)){
    p.push(' → ');
    b.started.forEach(function(id,j){if(j)p.push(', ');p.push(idEl(id));});
   }
  });
  var t=[];
  if(g.total)t.push(g.done+' of '+g.total+' implementation items done');
  if(g.holder)t.push(g.holder);
  if(g.branch)t.push(g.branch);
  if(g.since!==null)t.push('run '+age(Math.round((now-g.since)/1000)));
  if(g.last!==null)t.push('last event '+age(Math.round((now-g.last)/1000))+' ago');
  if(g.stale)t.push('no news for '+g.mins+' min');
  p.push(t.length?' · '+t.join(' · '):'');
  var d=line((g.stale?'lv-stale':'')+(g.stale&&!g.busy?' ':'')+(g.busy?'':'lv-idle'),p);
  if(g.wts.length)d.title='worktree '+g.wts.join(', ');
 });
 if(o.reserved.length){
  var q=['reserved: '],top=o.reserved.slice(0,6);
  top.forEach(function(id,i){if(i)q.push(', ');q.push(idEl(id));});
  if(o.reserved.length>top.length){
   var more=el('span','lv-more','+'+(o.reserved.length-top.length)+' items');
   more.title=o.reserved.join(', ');q.push(' ');q.push(more);
  }
  line('lv-reserved',q);
 }
 Array.prototype.forEach.call(document.querySelectorAll('a,code'),function(e){
  var k=s(e.textContent).trim();
  if(!own.call(o.marks,k))return;
  var m=o.marks[k];e.classList.add('lv-'+m.state);if(m.stale)e.classList.add('lv-stale');e.title=m.tip;
 });
 Array.prototype.forEach.call(document.querySelectorAll('table.rank td:first-child code'),function(e){
  var k=s(e.textContent).trim();
  if(own.call(o.target,k)&&e.parentNode)e.parentNode.appendChild(el('span','lv-prog',
   o.target[k].done+' of '+o.target[k].total+' in a worktree'));
 });
 Array.prototype.forEach.call(document.querySelectorAll('tr.sub td:nth-child(2) code'),function(e){
  var k=s(e.textContent).trim(),row=e.closest&&e.closest('tr'),c=row&&row.firstChild;
  if(own.call(o.prefix,k)&&c)c.appendChild(el('span','lv-badge',o.prefix[k]+' in progress'));
 });
 if(tbl&&tbl.parentNode&&box.children.length)tbl.parentNode.insertBefore(box,tbl);
}
function run(){
 try{var now=Date.now(),o=model(window.DQ_LIVE,now,STALE);if(o)draw(o,now);}catch(x){}
}
window.dqLiveModel=model;
run();
})();"""


def live_script(stale_minutes, items=None):
    """The tag that loads `live-status.js` from the page's folder (a failed load does nothing) and the overlay script
    (OV-D63 (1)); `stale_minutes` is `[live] stale_minutes`, `items` the implementation items of each change and goal (OV-D67 (3))."""
    data = json.dumps(items or {}, separators=(",", ":")).replace("<", "\\u003c")
    return ('<script src="live-status.js" onerror=""></script>'
            "<script>%s</script>" % LIVE_JS.replace("__STALE__", str(int(stale_minutes))).replace("__ITEMS__", data))


# OV-D64: the reload paints the finished page. A script in the head puts a class on the root element and the CSS hides
# the body under it (the layout is kept); the last script of the page removes it, and a timer of one second does too, so
# a failed script never leaves the page hidden. A viewer that runs no scripts never gets the class.
HOLD_CSS = ".dq-hold body{visibility:hidden}"
HOLD_JS = ("<script>(function(){var r=document.documentElement;r.classList.add('dq-hold');"
           "setTimeout(function(){r.classList.remove('dq-hold');},1000);})();</script>")
REVEAL_JS = "<script>document.documentElement.classList.remove('dq-hold');</script>"

# OV-D65 (1): the styles of the shell. Once the first frame is shown, the class `dq-shell` on the root element hides the
# page's own content (hidden, not removed, so a viewer without scripts shows the page as it was). A new frame is laid out
# at the full width of the shell, hidden and of height 0 until it reports its height; `dq-on` marks the visible one.
SHELL_CSS = (".dq-shell body{margin:0;padding:0}.dq-shell body>:not(#dq-frames){display:none}#dq-frames{position:relative}"
             "#dq-frames iframe{position:absolute;left:0;top:0;width:100%;height:0;border:0;visibility:hidden}"
             "#dq-frames iframe.dq-on{position:static;display:block;visibility:visible}")

# The five Changes columns and the canonical change status each counts (OV-D27).
CHANGE_STATUS_FIELD = [("c_open", "open"), ("c_accepted", "accepted"), ("c_done", "done"),
                       ("c_deferred", "deferred"), ("c_rejected", "rejected"), ("c_superseded", "superseded"),
                       ("c_blocked", "blocked")]  # OV-D55

# A deferred page reloads itself every 15 seconds by a script, so a viewer that runs no scripts leaves it alone (OV-D19).
RELOAD_JS = "<script>setTimeout(function(){location.reload();},15000);</script>"


def cell(field, value, first, toggle=None, href=None):
    cls = ["c", "g"] if first else ["c"]
    if value == 0:
        cls.append("z")
        return '<td class="%s">&middot;</td>' % " ".join(cls)
    if field in ATTENTION:
        cls.append(ATTENTION[field])
    if toggle and field in toggle:
        # `toggle` maps a field to the id of the detail row its number opens; the number is a label for the checkbox
        # in that row, which CSS alone turns into showing it (OV-D19).
        return '<td class="%s"><label class="tog" for="cb-%s" title="show the implementation items">%d</label></td>' % (
            " ".join(cls), toggle[field], value)
    if href and field in href:  # `href` maps a field to the page its number opens (OV-D15, OV-D27), in a new tab (OV-D8);
        # deferred-page links carry class="pg" so a no-script viewer shows them as plain text (OV-D21)
        pg = 'class="pg" ' if "-deferred-" in href[field] else ""
        return ('<td class="%s"><a %shref="%s" target="_blank" rel="noopener" title="list them">%d</a></td>'
                % (" ".join(cls), pg, html.escape(href[field]), value))
    return '<td class="%s">%d</td>' % (" ".join(cls), value)


def progress(c):
    pct = percent(c)
    if pct is None:
        return '<td class="g z">no implementation items</td>'
    return ('<td class="g"><span class="pct">%.0f%%</span> <span class="bar"><i style="width:%.1f%%"></i></span></td>'
            % (pct, pct))


def stale_cells(stale, stale_days):
    """Two cells: when the subsystem last changed, and the oldest item still waiting on a person."""
    if stale["last"] is None:
        last = '<td class="z">uncommitted</td>'
    else:
        age = days_ago(stale["last"])
        last = '<td class="%s">%s <span class="mute">(%dd)</span></td>' % (
            "stale" if age > stale_days else "",
            time.strftime("%Y-%m-%d", time.localtime(stale["last"])), age)
    if stale["oldest"] is None:
        oldest = '<td class="z">&middot;</td>'
    else:
        age = days_ago(stale["oldest"][0])
        oldest = '<td class="%s">%s <span class="mute">%dd</span></td>' % (
            "stale" if age > stale_days else "", html.escape(stale["oldest"][1]), age)
    return last + oldest


def row(cls, label_html, prefix_html, c, stale, stale_days, toggle=None, href=None, show_progress=True,
        git_age=True):
    out = ['<tr class="%s"><td class="name">%s</td><td>%s</td>' % (cls, label_html, prefix_html)]
    for _, fields in COLUMNS:
        for i, (f, _) in enumerate(fields):
            out.append(cell(f, c[f], i == 0, toggle, href))
    if show_progress:
        out.append(progress(c))
        if git_age:
            out.append(stale_cells(stale, stale_days))
    else:
        out.append('<td class="g z">&middot;</td>' + ('<td class="z">&middot;</td>' * 2 if git_age else ""))
    out.append("</tr>")
    return "".join(out)


def copies_dir(out_path):
    """The folder of the HTML copies of the docs, next to the page: `design-overview.files/` (OV-D11)."""
    return os.path.splitext(os.path.abspath(out_path))[0] + ".files"


def deferred_path(out_path, name):
    """The page of one kind's deferred items, next to the page: `design-overview-deferred-questions.html` (OV-D15)."""
    base, ext = os.path.splitext(os.path.abspath(out_path))
    return "%s-deferred-%s%s" % (base, name, ext or ".html")


def ref_status(ref, model):
    """What a deferred item waits on is now: 'todo', 'done; by XX-Dn', 'done', ... (OV-D15)."""
    t = model["tags"].get(ref)
    if t:
        return (t["word"] + t["detail"]).strip()
    if ref in model["impl_status"]:
        return model["impl_status"][ref]
    c = next((c for c in model["changes"] if c["id"] == ref), None)
    return (c["status"] or "no status") if c else "not defined"


def deferred_entry(ident_html, body_html, refs, model, ids, li_id=None, revisitable=False):
    """One deferred item, in a page or a subsystem's list: its id, its text and what it waits for (`until`), each id
    linked with its current status, and "can be revisited" when it is revisitable (OV-D15, OV-D68 (1))."""
    until = ""
    if refs:
        until = ' <span class="mute">until</span> ' + ", ".join(
            '%s <span class="mute">(%s)</span>' % (ids(r), ids(ref_status(r, model))) for r in refs)
    if revisitable:
        until += ' <b class="revisit">can be revisited</b>'
    return '<li%s><code>%s</code> %s%s</li>' % (' id="%s"' % html.escape(li_id) if li_id else "", ident_html,
                                                 body_html, until)


def deferred_items(field, holder):
    """The deferred items of one kind that a layer (its own changes) or a subsystem holds."""
    if field == "c_deferred":
        return revisit_first([c for c in holder.get("changes", []) if c["status"] == "deferred"])
    return revisit_first([d for d in holder.get("deferred", []) if d["field"] == field])


def revisit_first(items):
    """The entries that can be revisited come first in their group, the rest in their order (OV-D68 (1))."""
    return sorted(items, key=lambda i: not i.get("revisitable"))


def deferred_body(field, item, files, ids):
    """The text of a deferred entry: a change's title (a link to its file) and description, another item's text."""
    if field == "c_deferred":
        return "%s &mdash; %s" % (link(item["file"], item["title"] or item["id"], files), ids(item["desc"]))
    return ids(item["text"])


def item_id(field, item):
    return item["id"] if field == "c_deferred" else item["ident"]


def copy_href(path, files, anchor=None):
    """The link from the page to the HTML copy of a docs file (a path relative to the repository), and to an anchor
    in it. `files` is the name of the copies folder, which sits next to the page."""
    return "%s/%s.html%s" % (files, urllib.parse.quote(path), "#" + anchor if anchor else "")


def link(path, text, files):
    # OV-D8: a link to another file opens in a new tab, so the overview stays open; OV-D11: it opens the rendered copy.
    return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(copy_href(path, files)),
                                                                    html.escape(text))


def ids_html(text, defined, files, grammar):
    """`text` as inline Markdown (emphasis, code spans; raw HTML stays text, a Markdown link keeps only its text) with
    every defined id in it a link to its definition in the HTML copy of its file, opening in a new tab (OV-D8, OV-D11,
    OV-D35). An id nothing defines stays text."""
    def sub(m):
        path = defined.get(m.group(0))
        if path is None:
            return html.escape(m.group(0))
        href = copy_href(path, files, None if grammar.whole_file_id_re.fullmatch(m.group(0)) else m.group(0))
        return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(href), m.group(0))

    foreign = foreign_links(grammar)

    def foreign_sub(m):  # OV-D47: another project's id, a link only when its checkout defines it
        href = foreign.href(m.group(1), m.group(2))
        if href is None:
            return html.escape(m.group(0))
        return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(href), m.group(0))

    def link_ids(content):
        out, pos = [], 0
        found = [(m, sub) for m in grammar.id_link_re.finditer(content)]
        if foreign:
            found = sorted(found + [(m, foreign_sub) for m in grammar.foreign_re.finditer(content)],
                           key=lambda pair: pair[0].start())
        for m, make in found:
            if m.start() < pos:
                continue
            out.append(html.escape(content[pos:m.start()]))
            out.append(make(m))
            pos = m.end()
        out.append(html.escape(content[pos:]))
        return "".join(out)

    md = copies.renderer()
    parts, in_link = [], 0
    for tok in md.parseInline(text)[0].children or []:
        if tok.type == "link_open":
            in_link += 1
        elif tok.type == "link_close":
            in_link -= 1
        elif tok.type == "text":
            parts.append(link_ids(tok.content))
        elif tok.type == "code_inline":
            parts.append("<code>%s</code>" % link_ids(tok.content))
        elif tok.type in ("softbreak", "hardbreak"):
            parts.append(" ")
        elif tok.type == "image":
            parts.append(html.escape(tok.content))
        else:  # emphasis, strong, strikethrough: the renderer's own open and close tags
            parts.append(md.renderer.renderToken([tok], 0, md.options, {}))
    return "".join(parts)


def archive_path(out_path):
    """The page of the archived decisions, next to the page: `design-overview-archive.html` (OV-D59)."""
    base, ext = os.path.splitext(os.path.abspath(out_path))
    return "%s-archive%s" % (base, ext or ".html")


def archive_files(model):
    """{id: the archive.md that holds its entry} for every archived decision (OV-D59)."""
    return {ident: e["file"] for ident, e in model.get("archive", {}).items()}


def write_copies(out_path, defined, grammar, say=True, archive=None):
    """Brings the rendered copies of the docs next to the page up to date (OV-D11, OV-D12, OV-D22; `copies.py`).
    `archive` is `archive_files` of the model (OV-D59). Returns the number written; prints the folder line only when
    `say` (TC-D72)."""
    folder = copies_dir(out_path)
    written, kept, removed = copies.write_copies(
        grammar.repo, grammar.cfg.docs, folder,
        grammar.copy_def_re, grammar.copy_item_head_re,
        defined, grammar.id_link_re, grammar.whole_file_id_re, grammar.foreign_re, foreign_links(grammar),
        getattr(grammar, "icon", None), archive)
    timing.count("html copies written", written)  # TC-D85 (2): a cold run and a warm run show apart
    timing.count("html copies skipped", kept)
    if say:
        print("copies in %s: %d written, %d unchanged, %d removed" % (folder, written, kept, removed))
    return written


def render_deferred(model, out_path, field, name, noun, grammar):
    """The page of one kind's deferred items (OV-D15): grouped by layer, then subsystem; the changes page starts with
    the changes scoped to the project. Every entry is anchored by its id; every id links to its definition."""
    files = urllib.parse.quote(os.path.basename(copies_dir(out_path)))

    def ids(text):
        return ids_html(text, model["defined"], files, grammar)

    def entries(items):
        return "<ul>%s</ul>" % "".join(
            deferred_entry(ids(item_id(field, it)), deferred_body(field, it, files, ids), it["refs"], model, ids,
                           item_id(field, it), it.get("revisitable")) for it in items)
    title = "%s: deferred %s" % (html.escape(grammar.name), name)
    h = ["<!DOCTYPE html><html lang=en><meta charset=utf-8>" + icon_out.link(getattr(grammar, "icon", None))
         + "<title>%s</title>" % title, "<style>%s</style><body>" % CSS, "<h1>%s</h1>" % title,
         '<div class="sub">Every %s that is deferred, from <code>%s/</code>; the &ldquo;later&rdquo; column of the '
         '<a href="%s">overview</a> counts them.</div>'
         % (noun, html.escape(grammar.cfg.docs), html.escape(urllib.parse.quote(os.path.basename(out_path))))]
    total = 0
    if field == "c_deferred":
        own = revisit_first([c for c in model["changes"] if c["scope"] == "project" and c["status"] == "deferred"])
        if own:
            total += len(own)
            h += ['<h2 id="project">Project</h2>', entries(own)]
    for layer in model["layers"]:
        part = []
        own = deferred_items(field, layer)
        if own:
            part.append(entries(own))
        for s in layer["subsystems"]:
            items = deferred_items(field, s)
            if items:
                part += ['<h3 id="sub-%s">%s (<code>%s-</code>)</h3>' % (
                    html.escape(s["prefix"]), html.escape(s["name"]), html.escape(s["prefix"])), entries(items)]
        if part:
            total += len(own) + sum(len(deferred_items(field, s)) for s in layer["subsystems"])
            h.append('<h2 id="layer-%s">%s: %s</h2>' % (
                html.escape(layer["letter"]), html.escape(layer["letter"]), html.escape(layer["name"])))
            h += part
    if not total:
        h.append('<div class="mute">No %s is deferred.</div>' % noun)
    h.append(RELOAD_JS)
    return "\n".join(h)


def _id_order(ident):
    """Sorts decision 2 of a subsystem before decision 10 of it."""
    head, _, num = ident.rpartition("-D")
    return (head, int(num) if num.isdigit() else 0, ident)


def render_archive(model, out_path, grammar):
    """The page of the archived decisions (OV-D59): every superseded decision whose body is in an archive.md, grouped by
    layer, then subsystem. An entry has the id (a link to its stub), the tag, the superseding decision as a link, and a
    link to the full entry in the copy of archive.md."""
    files = urllib.parse.quote(os.path.basename(copies_dir(out_path)))

    def ids(text):
        return ids_html(text, model["defined"], files, grammar)

    title = "%s: archived decisions" % html.escape(grammar.name)
    h = ["<!DOCTYPE html><html lang=en><meta charset=utf-8>" + icon_out.link(getattr(grammar, "icon", None))
         + "<title>%s</title>" % title, "<style>%s</style><body>" % CSS, "<h1>%s</h1>" % title,
         '<div class="sub">Every decision that is superseded or replaced and archived, from the <code>archive.md</code> of its '
         'subsystem; back to the <a href="%s">overview</a>.</div>'
         % html.escape(urllib.parse.quote(os.path.basename(out_path)))]
    total = 0
    for layer in model["layers"]:
        part = []
        for s in layer["subsystems"]:
            idents = sorted((i for i, e in model.get("archive", {}).items() if s["archive"] and e["file"] == s["archive"]),
                            key=_id_order)
            if not idents:
                continue
            total += len(idents)
            lis = []
            for ident in idents:
                t = model["tags"].get(ident)
                tag = (t["word"] + t["detail"]).strip() if t else ""
                full = copy_href(s["archive"], files, ident)
                lis.append('<li id="%s"><code>%s</code> %s &mdash; <a href="%s" target="_blank" rel="noopener">'
                           'full entry</a></li>' % (html.escape(ident), ids(ident), ids(tag), html.escape(full)))
            part += ['<h3 id="sub-%s">%s (<code>%s-</code>)</h3>' % (
                html.escape(s["prefix"]), html.escape(s["name"]), html.escape(s["prefix"])),
                "<ul>%s</ul>" % "".join(lis)]
        if part:
            h.append('<h2 id="layer-%s">%s: %s</h2>' % (
                html.escape(layer["letter"]), html.escape(layer["letter"]), html.escape(layer["name"])))
            h += part
    if not total:
        h.append('<div class="mute">No decision is archived.</div>')
    h.append(RELOAD_JS)
    return "\n".join(h)


def heat_html(node):
    blocked = node["c"]["i_blocked"]
    extra = ' &middot; <span class="bad">%d blocked</span>' % blocked if blocked else ""
    style = 'style="background:%s"' % heat_color(node["pct"])
    if "children" not in node:
        return '<div class="node" %s><b>%s</b><br><span>%s%s</span></div>' % (
            style, html.escape(node["label"]), pct_text(node), extra)
    kids = "".join(heat_html(ch) for ch in node["children"])
    return '<div class="grp" %s><div class="t">%s <span>%s%s</span></div><div class="kids">%s</div></div>' % (
        style, html.escape(node["label"]), pct_text(node), extra, kids)


def edge_text(e):
    arrow = "&harr;" if e["mutual"] else "&rarr;"
    return "%s %s %s%s" % (e["from"], arrow, e["to"], " (%s)" % html.escape(e["label"]) if e["label"] else "")


def tool_origin():
    """Which dq-design made the page: 'dq-design v0.1.0' for a pinned tag or release, 'dq-design 0.1.0 (editable,
    C:/path)' for an editable install, 'dq-design 0.1.0 (git <commit>)' for an untagged git install, and the source folder
    when it runs from a checkout that is not installed."""
    from importlib import metadata
    try:
        dist = metadata.distribution("dq-design")
        direct = json.loads(dist.read_text("direct_url.json") or "{}")
    except (metadata.PackageNotFoundError, ValueError):
        pkg_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return "dq-design (from %s)" % pkg_dir.replace("\\", "/")
    version = package_version()  # TC-D142: the metadata version is not read
    if direct.get("dir_info", {}).get("editable"):
        url = direct.get("url", "")
        path = urllib.request.url2pathname(urllib.parse.urlsplit(url).path) if url.startswith("file:") else url
        return "dq-design %s (editable, %s)" % (version, path.replace("\\", "/"))
    vcs = direct.get("vcs_info")
    if vcs:
        ref, commit = vcs.get("requested_revision"), vcs.get("commit_id", "")[:7]
        return "dq-design %s" % ref if ref else "dq-design %s (git %s)" % (version, commit)
    return "dq-design %s" % version


def rank_table_html(blockers, empty, ids):
    """`ids` escapes a text and links the ids in it (`ids_html`). No "Defined at" column: a defined blocker links to
    its definition (OV-D13)."""
    if not blockers:
        return '<div class="mute">%s</div>' % html.escape(empty)
    h = ['<table class="rank"><thead><tr><th class="l">Blocker</th><th class="l">Kind</th><th>Blocks</th>'
         '<th class="l">Items</th></tr></thead><tbody>']
    for b in blockers:
        h.append('<tr><td class="l"><b>%s</b></td><td class="l">%s</td><td>%d</td><td class="l">%s</td></tr>' % (
            ids(b["id"]), b["kind"], len(b["items"]), ids(", ".join(b["items"]))))
    h.append("</tbody></table>")
    return "".join(h)


def render_html(model, out_path, stale_days, grammar, live_stale_minutes=None):
    """The overview page. `live_stale_minutes` (`[live] stale_minutes`) adds the live overlay of OV-D63; None leaves it
    out (`[live] enabled` false, and site mode)."""
    layers, prefixes = model["layers"], {s["prefix"] for l in model["layers"] for s in l["subsystems"]}
    files = urllib.parse.quote(os.path.basename(copies_dir(out_path)))  # the copies folder, next to the page

    def ids(text):
        return ids_html(text, model["defined"], files, grammar)

    def blocker_label(ref):
        return "%s (%s)" % (ref, blocker_kind(ref, prefixes, model["tags"], model["impl_status"]))

    # The pages of the deferred items, next to this one (OV-D15), and the rendered copy of changes.md (OV-D24, OV-D27).
    pages = {f: urllib.parse.quote(os.path.basename(deferred_path(out_path, name))) for f, name, _ in DEFERRED_PAGES}
    changes_copy = copy_href(grammar.cfg.docs + "/changes.md", files)
    change_hrefs = {f: changes_copy for f, _ in CHANGE_STATUS_FIELD}
    # OV-D59 (4): a non-zero count of superseded decisions opens the archive page, the same from every row
    change_hrefs["d_superseded"] = urllib.parse.quote(os.path.basename(archive_path(out_path)))

    def change_details(changes_list):
        """Expandable list items for every non-empty change column on a local row (OV-D27)."""
        details = OrderedDict()
        for f, st in CHANGE_STATUS_FIELD:
            items = [c for c in changes_list if c["status"] == st]
            if not items:
                continue
            if f == "c_deferred":
                details[f] = [deferred_entry(
                    '<a class="pg" href="%s#%s" target="_blank" rel="noopener">%s</a>' % (
                        html.escape(pages[f]), urllib.parse.quote(c["id"]), html.escape(c["id"])),
                    deferred_body(f, c, files, ids), c["refs"], model, ids,
                    revisitable=c.get("revisitable")) for c in revisit_first(items)]
            elif f == "c_blocked":  # OV-D49: the detail row names the blockers
                details[f] = ['<li><code>%s</code> %s waits on %s &mdash; %s</li>' % (
                    ids(c["id"]), link(c["file"], c["title"] or c["id"], files),
                    ", ".join("<b>%s</b>" % ids(blocker_label(r)) for r in blockers(grammar, c["detail"])),
                    ids(c["desc"])) for c in items]
            else:
                details[f] = ['<li><code>%s</code> %s &mdash; %s</li>' % (
                    ids(c["id"]), link(c["file"], c["title"] or c["id"], files), ids(c["desc"])) for c in items]
        return details

    git_age = model.get("git_age", True)  # OV-D50

    def emit_details(details, toggle):
        for f, lis in details.items():
            h.append('<tr class="detail" id="%s"><td colspan="%d"><input type="checkbox" class="tog" id="cb-%s" '
                     'autocomplete="off" hidden><ul>%s</ul></td></tr>'
                     % (toggle[f], N_COLS - (0 if git_age else 2), toggle[f], "".join(lis)))

    h = ["<!DOCTYPE html><html lang=en><meta charset=utf-8>" + icon_out.link(getattr(grammar, "icon", None))
         + "<title>%s design overview</title>" % html.escape(grammar.name) + HOLD_JS,  # OV-D64 (1)
         "<style>%s</style><body>" % (CSS + HOLD_CSS + SHELL_CSS + (LIVE_CSS if live_stale_minutes is not None else "")),
         "<h1>%s design overview</h1>" % html.escape(grammar.name)]
    if copies.has_changelog(grammar.repo):  # OV-D41: under the title, only when the copy of OV-D40 exists
        h.append('<div class="sub">%s</div>' % link(copies.CHANGELOG, "Changelog", files))
    h += [
         '<div class="sub">%d layers, %d subsystems. Generated from <code>%s/</code> by '
         "<code>%s</code> on %s.</div>"
         % (len(layers), sum(len(l["subsystems"]) for l in layers), html.escape(grammar.cfg.docs),
            html.escape(tool_origin()),
            time.strftime("%Y-%m-%d %H:%M %Z")),
         '<table id="overview"><thead><tr><th class=name rowspan=2>Layer / subsystem</th><th rowspan=2>Prefix</th>']
    for n, (title, fields) in enumerate(COLUMNS, 1):
        h.append('<th class="grp g g%d" colspan="%d">%s</th>' % (n, len(fields), title))
    h.append("<th class=g rowspan=2>Implemented</th>")
    if git_age:
        h.append("<th rowspan=2>Last change</th><th rowspan=2>Oldest waiting</th>")
    h.append("</tr><tr>")
    for title, fields in COLUMNS:
        for i, (f, label) in enumerate(fields):
            tip = "%s: %s" % (title, label) + (" (%s)" % LABEL_MEANS[label] if label in LABEL_MEANS else "")
            text = '<span class="full">%s</span><span class="short">%s</span>' % (label, label[0])
            if f in pages:  # a "later" header opens the page of that kind's deferred items (OV-D15, OV-D21)
                text = '<a class="pg" href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(pages[f]), text)
            h.append('<th class="%s" title="%s">%s</th>' % ("c g" if i == 0 else "c", html.escape(tip), text))
    h.append("</tr></thead><tbody>")
    # OV-D25: the top row carries the project prefix, like a layer row's letter.
    # OV-D27: rollup change totals link to changes.md.html; other deferred totals keep their deferred page.
    h.append(row("root", "%s: All of %s" % (html.escape(grammar.cfg.project_prefix), html.escape(grammar.name)), "",
                 model["root"], model["root_stale"], stale_days, href={**pages, **change_hrefs}, git_age=git_age))
    if has_own_changes(model["root_own"]):  # OV-D26, OV-D27: project-scoped changes get their own expandable sub-row.
        p_details = change_details([c for c in model["changes"] if c["scope"] == "project"])
        p_toggle = {f: "%s-project" % f for f in p_details}
        h.append(row("sub own", "Project-scoped", "", model["root_own"], None, stale_days,
                     toggle=p_toggle or None, show_progress=False, git_age=git_age))
        emit_details(p_details, p_toggle)
    for layer in layers:
        layer_href = {f: "%s#layer-%s" % (p, urllib.parse.quote(layer["letter"])) for f, p in pages.items()}
        layer_href.update(change_hrefs)
        h.append(row("layer", "%s: %s" % (layer["letter"], html.escape(layer["name"])), "",
                     layer["total"], layer["stale"], stale_days, href=layer_href, git_age=git_age))
        if has_own_changes(layer["own"]):  # OV-D26, OV-D27: layer-scoped changes get their own expandable sub-row.
            l_details = change_details(layer["changes"])
            l_toggle = {f: "%s-layer-%s" % (f, layer["letter"]) for f in l_details}
            h.append(row("sub own", "Layer-scoped", "", layer["own"], None, stale_days,
                         toggle=l_toggle or None, show_progress=False, git_age=git_age))
            emit_details(l_details, l_toggle)
        for s in layer["subsystems"]:
            name = link(s["design"], s["name"], files) if s["design"] else html.escape(s["name"])
            if s["impl"]:
                name += " <code>(%s)</code>" % link(s["impl"], "impl", files)
            cls = "sub" if s["impl"] else "sub notstarted"
            details = change_details(s["changes"])  # OV-D27: all five change columns expand on local rows
            if s["blocked"]:
                details["i_blocked"] = [
                    "<li><code>%s</code> waits on %s &mdash; %s</li>" % (
                        ids(b["id"]), ", ".join("<b>%s</b>" % ids(blocker_label(r))
                                                for r in b["blocked_by"]), ids(b["desc"]))
                    for b in s["blocked"]]
            for f in ("q_blocked", "d_blocked", "r_blocked"):  # OV-D49: a blocked item names its blockers
                lis = ['<li><code>%s</code> waits on %s &mdash; %s</li>' % (
                    ids(w["ident"]), ", ".join("<b>%s</b>" % ids(blocker_label(r)) for r in w["blockers"]),
                    ids(w["text"])) for w in s["blocked_tags"] if w["field"] == f]
                if lis:
                    details[f] = lis
            for f in ("q_todo", "d_proposed", "r_todo"):  # OV-D36: the id links to the definition; no path and line
                lis = ['<li><code>%s</code> %s</li>' % (ids(w["ident"]), ids(w["text"]))
                    for w in s["waiting"] if w["field"] == f]
                if lis:
                    details[f] = lis
            for f, _, _ in DEFERRED_PAGES:  # each entry leads to its place on the kind's page (OV-D15)
                if f == "c_deferred":
                    continue  # already built by change_details
                lis = [deferred_entry(
                    '<a class="pg" href="%s#%s" target="_blank" rel="noopener">%s</a>' % (
                        html.escape(pages[f]), urllib.parse.quote(item_id(f, it)), html.escape(item_id(f, it))),
                    deferred_body(f, it, files, ids), it["refs"], model, ids,
                    revisitable=it.get("revisitable")) for it in deferred_items(f, s)]
                if lis:
                    details[f] = lis
            toggle = {f: "%s-%s" % (f, s["prefix"]) for f in details}
            h.append(row(cls, name, "<code>%s-</code>" % s["prefix"], s["c"], s["stale"], stale_days,
                         toggle or None, href={"d_superseded": change_hrefs["d_superseded"]}, git_age=git_age))
            emit_details(details, toggle)
    h.append("</tbody></table>")
    h.append('<div class="leg">A change counts in its own row and rolls up into the layer and top rows above it; '
             "project- and layer-scoped changes appear on their own indented sub-rows. Every non-zero Changes count is "
             "clickable: local rows expand an inline list, and rollup totals open the changes index. "
             "Yellow cell = work waiting on a person (change open or accepted, research todo, question open, "
             "decision proposed; only shown when above zero). Red = blocked implementation item. Click any of "
             "these numbers to list the items (for a blocked one, what it waits on). A blocked change, question, "
             "research topic or decision (tagged <code>blocked by</code>) is counted in its group's blocked column "
             "and not in the column it came from. &middot; = zero. &ldquo;Implemented&rdquo; is done / "
             "(done + active + todo + blocked), cancelled (dropped) and superseded implementation items excluded. &ldquo;later&rdquo; counts "
             "the deferred items; its header, and its numbers in the top and layer rows, open a page that lists "
             "them. On a narrow window the column headers show their first letter; hover for the "
             "name. A subsystem with no "
             "<code>implementation.md</code> shows no implementation items rather than 0%.")
    if git_age:
        h.append("<br>&ldquo;Last change&rdquo; is "
                 "the newest commit touching the subsystem's design.md or implementation.md. &ldquo;Oldest "
                 "waiting&rdquo; is the oldest open question, proposed decision or research todo, dated by the "
                 "commit that last changed the line that names it (so rewording a line restarts its clock). "
                 "Amber when older than %d days." % stale_days)
    h.append("</div>")
    revisit = revisitable_ids(model)  # OV-D68 (2): a line below the table, absent when there is none
    if revisit:
        h.append('<div class="revisit-line"><b>To revisit:</b> %s</div>' % ", ".join(ids(i) for i in revisit))

    live = live_changes(model, LIVE_CHANGE)
    h.append("<h2>Changes: open, accepted and blocked</h2>")
    if not live:
        h.append('<div class="mute">No change is open, accepted or blocked.</div>')
    else:
        h.append('<table class="rank"><thead><tr><th class="l">Change</th><th class="l">Status</th>'
                 '<th class="l">Scope</th><th class="l">Spawned</th><th class="l">Description</th></tr></thead><tbody>')
        for c in live:
            h.append('<tr><td class="l"><code>%s</code> %s</td><td class="l">%s</td><td class="l">%s</td>'
                     '<td class="l">%s</td><td class="l">%s</td></tr>' % (
                         ids(c["id"]), link(c["file"], c["title"] or c["id"], files),
                         ids(change_status_cell(c)), html.escape(c["scope"]),
                         ids(spawned_cell(c["spawned"], model, grammar)), ids(change_description(c))))
        h.append("</tbody></table>")

    goals = model.get("goal_summaries") or []
    if goals:  # OV-D39: a project with no goal has no section
        word = html.escape(grammar.cfg.goal_word)
        h.append("<h2>%ss: planned and active</h2>" % word.capitalize())
        h.append('<div class="mute">%s</div>' % link(grammar.cfg.docs + "/goals.md", "Every %s" % grammar.cfg.goal_word,
                                                     files))
        shown = sorted((g for g in goals if g["status"] in ("active", "planned")), key=lambda g: g["status"] != "active")
        if not shown:
            h.append('<div class="mute">No %s is planned or active.</div>' % word)
        else:
            h.append('<table class="rank"><thead><tr><th class="l">%s</th><th class="l">Status</th><th>Done</th>'
                     '<th class="l">Next</th><th class="l">Held up by</th><th class="l">Description</th></tr></thead>'
                     '<tbody>' % word.capitalize())
            for g in shown:
                nxt = "nothing left: mark it done" if g["nothing_left"] else ids(g["next_ready"] or "")
                h.append('<tr><td class="l"><code>%s</code> %s</td><td class="l">%s</td><td>%d / %d</td>'
                         '<td class="l">%s</td><td class="l">%s</td><td class="l">%s</td></tr>' % (
                             html.escape(g["id"]), link(g["file"], g["title"] or g["id"], files), g["status"],
                             g["done"], g["total"], nxt, ids(", ".join(g["holding"])), ids(g["description"])))
            h.append("</tbody></table>")

    waiting = [b for b in model["blockers"] if b["waiting"]]
    other = [b for b in model["blockers"] if not b["waiting"]]
    h.append("<h2>Decide next: what blocks the most implementation items</h2>")
    h.append(rank_table_html(waiting, "Nothing blocked waits on a person.", ids))
    if other:
        h.append("<h2>Other things implementation items wait on</h2>")
        h.append(rank_table_html(other, "", ids))

    h.append("<h2>Dependency view: completion by subsystem</h2>")
    h.append('<div class="hm">%s</div>' % "".join(heat_html(g) for g in model["diagram"]["groups"]))
    h.append('<div class="leg">The layer diagram of <code>' + html.escape(grammar.cfg.docs + "/" + grammar.cfg.readme) +
             "</code>; a layer builds on the ones below it. Colour = implemented share, from red (0%%) to green (100%%); "
             '<span class="key" style="background:#e3e6ea"></span> grey = no implementation items. Exceptions to '
             "&ldquo;builds on the layer below&rdquo;: %s.</div>"
             % "; ".join(edge_text(e) for e in model["diagram"]["edges"]))
    if live_stale_minutes is not None:  # OV-D63 (1): after the page, before the reload script; each load draws it again
        h.append(live_script(live_stale_minutes, live_items(model)))
    # OV-D19: the open detail rows (their checked boxes) are kept in the tab's sessionStorage, written on every toggle
    # and before the 15-second reload, and checked again on load. A viewer that runs no scripts never reloads.
    # OV-D65 (2): a page whose URL hash has `#frame` is the frame of the shell. The hash is `#frame` or
    # `#frame&open=<id>,<id>,...` (the ids of the open detail rows; ids hold no `,` or `&`). The frame keeps nothing in
    # sessionStorage, never reloads, reopens the rows of the hash (an unknown id is ignored) and tells its parent by
    # postMessage({dqFrame:1,height:N,open:[ids]}) on load, on each toggle and on a resize.
    h.append("<script>var K='dq-design-open:'+location.pathname,S=null,"
             "H=location.hash.replace(/^#/,'').split('&'),F=H.indexOf('frame')>=0;"
             "if(!F){try{S=window.sessionStorage;}catch(x){S=null;}}"
             "function load(){if(F){var r=[];H.forEach(function(p){if(p.indexOf('open=')===0)"
             "r=p.slice(5).split(',').filter(Boolean);});return r;}"
             "try{return JSON.parse(S&&S.getItem(K)||'[]');}catch(x){return [];}}"
             "function ids(){var o=[];document.querySelectorAll('input.tog:checked').forEach("
             "function(b){o.push(b.closest('tr.detail').id);});return o;}"
             "function save(){if(!S)return;try{S.setItem(K,JSON.stringify(ids()));}catch(x){}}"
             "function tell(){if(!F)return;try{window.parent.postMessage({dqFrame:1,"
             "height:document.documentElement.scrollHeight,open:ids()},'*');}catch(x){}}"
             "load().forEach(function(i){var b=document.getElementById('cb-'+i);if(b&&b.classList.contains('tog'))"
             "b.checked=true;});"
             "document.addEventListener('change',function(e){if(e.target.matches('input.tog'))save();});"
             "document.addEventListener('change',function(e){if(e.target.matches('input.tog'))tell();});"
             # OV-D65 (1), (3), (4): the shell. The frame links all open in a new tab (OV-D8), so `<base target=_top>` only
             # guards a link without a target. Every 15 s a hidden iframe of this file is added with `#frame&open=<ids>`
             # (W, the open ids the shell keeps, also in sessionStorage as OV-D19 says). A frame is swapped in, in one step
             # (sized to its height, shown, the old frame removed, the page's own content hidden by the class dq-shell),
             # when its `load` event has fired AND it has sent two messages: the shell cannot read a file:/// frame, and
             # the frame posts at the end of its script and again on its window load, which is after its last script
             # removed `dq-hold` (OV-D64), whichever of that message and the `load` event the shell sees first. A frame
             # not swapped in after 10 s is removed and the old content stays. No scripts: none of this runs.
             "if(F){var bs=document.createElement('base');bs.target='_top';document.head.appendChild(bs);}"
             "else{var W=ids(),V=null,P=null,B=null,D=document.documentElement;"
             "function keep(a){W=a;if(!S)return;try{S.setItem(K,JSON.stringify(a));}catch(x){}}"
             "function put(f,h){if(h>0)f.style.height=h+'px';}"
             "function drop(f){if(f&&f.parentNode)f.parentNode.removeChild(f);}"
             "function ready(f){if(P!==f||!f.dqL||f.dqN<2)return;var o=V;put(f,f.dqH);f.className='dq-on';"
             "D.classList.add('dq-shell');V=f;P=null;drop(o);keep(f.dqO);}"
             "function tick(){setTimeout(tick,15000);drop(P);P=null;var f=document.createElement('iframe');"
             "f.dqN=0;f.dqL=false;f.dqH=0;f.dqO=W;f.setAttribute('scrolling','no');"
             "f.addEventListener('load',function(){f.dqL=true;ready(f);});"
             "f.src=location.href.split('#')[0]+'#frame&open='+W.join(',');"
             "if(!B){B=document.createElement('div');B.id='dq-frames';document.body.appendChild(B);}"
             "B.appendChild(f);P=f;setTimeout(function(){if(P===f){P=null;drop(f);}},10000);}"
             "window.addEventListener('message',function(e){var m=e.data;if(!m||m.dqFrame!==1)return;"
             "var h=+m.height||0,o=Array.isArray(m.open)?m.open:[];"
             "if(P&&e.source===P.contentWindow){P.dqN++;P.dqH=h;P.dqO=o;ready(P);}"
             "else if(V&&e.source===V.contentWindow){put(V,h);keep(o);}});"
             "document.addEventListener('change',function(e){if(e.target.matches('input.tog'))W=ids();});"
             "setTimeout(tick,15000);}"
             # When the table would be wider than the window, the column headers show only their first letter.
             "function fit(){var t=document.getElementById('overview'),d=document.documentElement;"
             "t.classList.remove('narrow');if(d.scrollWidth>d.clientWidth)t.classList.add('narrow');}"
             "window.addEventListener('resize',function(){fit();tell();});fit();tell();"
             "window.addEventListener('load',tell);"
             "</script>")
    h.append(REVEAL_JS)  # OV-D64 (2): the last script of the page
    return "\n".join(h)
