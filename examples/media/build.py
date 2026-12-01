"""The page body for the media section. tools/build_site.py reads BODY."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import FACTS, e, svg  # noqa: E402

PROSE = ("An agent opens a pull request of 970 lines. Reviewed with care, at 200 lines an hour, it takes 4 h 51 min; a 24-line change takes 7 min. "
         "Size also costs attention: reviewers found 59% of the planted defects in a small change, and 35% in a large one. Place can matter too: 61% found one defect when its file came first, "
         "and 36% when it came last; for a second defect, the gap was too small to tell from chance. So keep changes small, and put the part that decides first. "
         "Splitting one mixed change, in another study, cut false alarms and showed no gain in defects found.")
BUL = "<ul>%s</ul>" % "".join("<li>%s</li>" % e(t) for _, t in FACTS)
TAB = ('<div class="scroll"><table><thead><tr><th></th><th>Better</th><th>Worse</th></tr></thead><tbody>'
       "<tr><td>Time to review with care</td><td>24 lines: 7 min</td><td>970 lines: 4 h 51 min</td></tr><tr><td>Planted defects found</td><td>small change: 59%</td><td>large change: 35%</td></tr>"
       "<tr><td>One defect found</td><td>its file first: 61%</td><td>its file last: 36%</td></tr><tr><td>A second defect</td><td colspan=\"2\">gap too small to tell from chance</td></tr><tr><td>So</td><td colspan=\"2\">Keep changes small, and put the part that decides first.</td></tr><tr><td>Splitting a mixed change</td><td>fewer false alarms</td><td>no gain in defects found</td></tr></tbody></table></div>")
DIA = '<div class="dia">%s</div>' % "".join(svg(i) for i in range(4))
CARD = lambda cls: "".join('<div class="fr" data-f="%d"%s>%s<p>%s</p></div>' % (i, "" if i == 0 else " hidden", svg(i), e(t)) for i, (_, t) in enumerate(FACTS))
ANI = '<div id="ani">%s</div><p class="note" id="anin">Plays once, six seconds a drawing. You cannot stop it or go back.</p>' % CARD("a")
STEP = '<div id="stp">%s</div><p class="ctl"><button type="button" id="back" disabled>Back</button> <button type="button" id="next">Next</button> <span id="where">1 of 4</span></p>' % CARD("s")
VID = '<video controls playsinline preload="metadata" src="media/attention.mp4" aria-label="The four drawings with captions, 22 seconds, no sound"></video><p class="note">The four drawings with captions. No voice.</p>'
INT = ('<div class="int"><p><label for="ln">Lines in the change: <b id="lnv">970</b></label><input id="ln" type="range" min="24" max="970" value="970"><br>Time to review with care: <b id="tm">4 h 51 min</b></p>'
       '<p>Size of the change: <button type="button" data-k="size" data-v="59" aria-pressed="false">small</button> <button type="button" data-k="size" data-v="35" aria-pressed="true">large</button> Planted defects found: <b id="size">35%</b></p>'
       '<p>The defect\'s file: <button type="button" data-k="pos" data-v="61" aria-pressed="false">first</button> <button type="button" data-k="pos" data-v="36" aria-pressed="true">last</button> That defect found by: <b id="pos">36%</b></p>'
       "<p>For a second defect, the gap by position was too small to tell from chance.</p><p>So: keep changes small, and put the part that decides first. Splitting one mixed change, in another study, cut false alarms and showed no gain in defects found.</p></div>")
# id, tab, body, who sets the pace, can you search it, see all at once
MEDIA = [("prose", "Paragraph", "<p>%s</p>" % e(PROSE), "you", "yes", "yes"), ("bullets", "Bullets", BUL, "you", "yes", "yes"), ("table", "Table", TAB, "you", "yes", "yes"),
         ("diagram", "Diagram", DIA, "you", "labels", "yes"), ("animation", "Animation", ANI, "it does", "no", "no"), ("steps", "Steps", STEP, "you", "no", "no"),
         ("video", "Video", VID, "it does; you can pause", "no", "no"), ("interactive", "Interactive", INT, "you", "no", "only what you try")]
ASK = [("How long does careful review of the 970 lines take?", ["about 1 hour", "about 2 and a half hours", "about 5 hours", "about 9 hours"], 2),
       ("What share of the planted defects was found in the large change?", ["22%", "35%", "47%", "59%"], 1),
       ("The defect's file moved from first to last. The share who found it went from", ["36% to 61%", "59% to 35%", "61% to 36%", "61% to 52%"], 2),
       ("A 600-line change has its permission check in the last file. What do these facts suggest?", ["Write a longer description", "Put the permission check first", "Ask for a second reviewer", "Split it, to find more defects"], 1)]

CSS = """<style>
.md svg text { font: 18px var(--sans); fill: var(--fg) } .md svg .h { font-size: 23px; font-weight: 600 } .md svg .v { font-weight: 600 } .md svg .in { fill: #1b211f }
.md svg .good { fill: #5fbfa9 } .md svg .bad { fill: #eeaa55 } .md svg .rest { fill: var(--rule) } .md svg .ar { stroke: var(--fg); stroke-width: 2; fill: none } .md svg .tip { fill: var(--fg) }
.md svg, .md video { display: block; width: 100%; max-width: 760px; height: auto; background: var(--panel); border: 1px solid var(--rule) } .dia { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 340px), 1fr)); gap: 10px }
.tabs { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 14px } .md button, .md input { font: inherit } .md button { color: var(--fg); background: none; border: 1px solid var(--fg); padding: 5px 12px; cursor: pointer } .md button:disabled { opacity: .45; cursor: default }
.md button[aria-selected=true], .md button[aria-pressed=true], .md button.go { background: var(--fg); color: var(--bg) } .md :focus-visible { outline: 2px solid var(--changed); outline-offset: 2px } .md [hidden] { display: none !important }
.pane { border-top: 2px solid var(--fg); padding: 16px 0 8px; min-height: 120px } .note { color: var(--muted); font-size: 15px } .int input { width: min(100%, 420px); display: block; margin: 6px 0 } .pane > p { max-width: 44em } fieldset { border: 0; border-top: 1px solid var(--rule); margin: 0; padding: 12px 0 } legend { font-weight: 600; padding: 0; float: left; width: 100%; margin-bottom: 4px } fieldset label { display: block; clear: both; padding: 3px 0 } .right { color: var(--ok); font-weight: 600 } .wrong { color: var(--crit); font-weight: 600 }
</style>"""

JS = """<script>
(function () {
  var ASK = @ASK, $ = function (i) { return document.getElementById(i); }, panes = [].slice.call(document.querySelectorAll('.pane')), tabs = [].slice.call(document.querySelectorAll('[role=tab]'));
  var dealt = null, t0 = 0, took = 0, timers = [], calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function fr(box, n) { [].forEach.call(box.children, function (c, i) { c.hidden = i !== n; }); }
  function stop() { timers.forEach(clearTimeout); timers = []; var v = document.querySelector('.pane video'); if (v) { v.pause(); } }
  function play() { fr($('ani'), 0); [1, 2, 3].forEach(function (n) { timers.push(setTimeout(function () { fr($('ani'), n); }, 6000 * n)); }); }
  function show(id) { stop(); panes.forEach(function (p) { p.hidden = p.id !== 'p-' + id; }); tabs.forEach(function (b) { var on = b.id === 't-' + id; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; });
    if (id === 'animation') { if (calm) { [].forEach.call($('ani').children, function (c) { c.hidden = false; }); $('anin').textContent = 'Your device asks for less motion, so all four drawings are shown.'; } else { play(); } } }
  function deal() { var m = tabs.filter(function (b) { return !(calm && b.id === 't-animation'); }), b = m[Math.floor(Math.random() * m.length)]; dealt = b.id.slice(2); $('start').hidden = true; $('done').hidden = false; $('dealt').textContent = 'You were dealt: ' + b.textContent.toLowerCase() + '. Take what time you need.'; show(dealt); t0 = Date.now(); }
  function quiz() { took = Math.round((Date.now() - t0) / 1000); stop(); panes.forEach(function (p) { p.hidden = true; }); $('done').hidden = true; $('dealt').textContent = 'From memory.';
    $('qs').innerHTML = ASK.map(function (a, i) { return '<fieldset><legend>' + a[0] + '</legend>' + a[1].map(function (o, j) { return '<label><input type="radio" name="q' + i + '" value="' + j + '"> ' + o + '</label>'; }).join('') + '</fieldset>'; }).join('');
    $('quiz').hidden = false; }
  function mark(ev) { ev.preventDefault(); var n = 0, out = ASK.map(function (a, i) { var c = document.querySelector('input[name=q' + i + ']:checked'), ok = c && +c.value === a[2]; n += ok ? 1 : 0;
      return '<li><span class="' + (ok ? 'right' : 'wrong') + '">' + (ok ? 'Right' : c ? 'Missed' : 'No answer') + '</span>: ' + a[0] + ' ' + a[1][a[2]] + '.</li>'; }).join('');
    $('quiz').hidden = true; $('res').innerHTML = '<p><b>' + n + ' of 4, after ' + took + ' seconds</b> with the ' + dealt + '. One reader and one try say nothing about the medium. Now look at the others: they have a head start, because you know the story.</p><ul>' + out + '</ul>'; $('res').hidden = false; unlock(dealt); }
  function unlock(id) { $('start').hidden = true; $('done').hidden = true; $('dealt').textContent = ''; $('tabs').hidden = false; show(id || 'prose'); }
  tabs.forEach(function (b, i) { b.addEventListener('click', function () { show(b.id.slice(2)); }); b.addEventListener('keydown', function (ev) { var d = ev.key === 'ArrowRight' ? 1 : ev.key === 'ArrowLeft' ? -1 : 0; if (d) { var n = tabs[(i + d + tabs.length) % tabs.length]; n.focus(); n.click(); } }); });
  $('go').addEventListener('click', deal); $('skip').addEventListener('click', function () { unlock(); }); $('fin').addEventListener('click', quiz); $('quiz').addEventListener('submit', mark);
  var at = 0; function step(d) { at += d; fr($('stp'), at); $('back').disabled = at === 0; $('next').disabled = at === 3; $('where').textContent = (at + 1) + ' of 4'; }
  $('back').addEventListener('click', function () { step(-1); }); $('next').addEventListener('click', function () { step(1); });
  $('ln').addEventListener('input', function () { var m = Math.round(this.value * 60 / 200); $('lnv').textContent = this.value; $('tm').textContent = m < 120 ? m + ' min' : Math.floor(m / 60) + ' h ' + (m % 60) + ' min'; });
  [].forEach.call(document.querySelectorAll('[data-k]'), function (b) { b.addEventListener('click', function () { [].forEach.call(document.querySelectorAll('[data-k=' + b.dataset.k + ']'), function (x) { x.setAttribute('aria-pressed', x === b); }); $(b.dataset.k).textContent = b.dataset.v + '%'; }); });
  $('start').hidden = false; $('tabs').hidden = true; panes.forEach(function (p) { p.hidden = true; });
})();
</script>"""

tabs = "".join('<button type="button" role="tab" id="t-%s" aria-controls="p-%s" aria-selected="false">%s</button>' % (m[0], m[0], m[1]) for m in MEDIA)
panes = "".join('<section class="pane" role="tabpanel" id="p-%s" aria-labelledby="t-%s">%s</section>' % (m[0], m[0], m[2]) for m in MEDIA)
rows = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (m[1], m[3], m[4], m[5]) for m in MEDIA)
BODY = CSS + """<div class="md"><h1>The same four facts, eight ways</h1>
<p class="lead">Which one would you want in a pull request? You get one at random, then four questions from memory. After that, all eight open.</p>
<div id="start" hidden><button type="button" class="go" id="go">Deal me one</button> <button type="button" id="skip">Skip to all eight</button><p class="note">Dealt at random because the second version you see has a head start: by then you know the story. Nothing is saved or sent.</p></div>
<p id="dealt" aria-live="polite"></p><div id="res" hidden></div><div class="tabs" id="tabs" role="tablist" aria-label="Medium">%s</div>
%s
<p id="done" hidden><button type="button" class="go" id="fin">Done reading</button></p>
<form id="quiz" hidden><div id="qs"></div><button type="submit" class="go">Check</button></form>
<h2 class="t">What differs</h2><div class="scroll"><table><thead><tr><th>Medium</th><th>Who sets the pace</th><th>Can you search it</th><th>All of it at once</th></tr></thead><tbody>%s</tbody></table></div>
<p class="note">The animation, steps and video use the diagram's own drawings. This page shows how each feels. It is not a study: no results are kept, the questions come straight after, and the interactive version leaves out what you do not try. The figures and their sources are on <a href="readers-context.html">the reader's sheet</a>.</p></div>
%s""" % (tabs, panes, rows, JS.replace("@ASK", json.dumps([list(a) for a in ASK])))
