(function () {
  var sheet = document.getElementById('sheet');
  var covers = Array.prototype.slice.call(sheet.querySelectorAll('.cover'));
  var noteEls = Array.prototype.slice.call(document.querySelectorAll('#notes li'));
  var stateButtons = Array.prototype.slice.call(sheet.querySelectorAll('[data-state-btn]'));
  var lensButtons = Array.prototype.slice.call(sheet.querySelectorAll('button[data-lens]'));
  var lensRows = Array.prototype.slice.call(sheet.querySelectorAll('.lensrow'));
  // Which covers a lens lifts, per state.
  var LIFT = {
    conn: { today: ['change'], existing: ['change'], 'with': ['decl', 'change'] },
    image: { today: ['change'], existing: ['change'], 'with': ['change'] },
    perf: { today: ['change'], existing: ['change'], 'with': ['change'] },
    deny: { today: [], 'with': ['deny', 'decl'] },
    local: { today: [], 'with': ['decl'] },
    port: { today: [], 'with': ['decl'] }
  };
  // Which chips a lens is about, per state, for the count under the headline.
  var MATCH = {
    conn: { today: '#main g.dim.k-conn', existing: '#main g.dim.k-conn', 'with': '#main g.dim.k-conn' },
    image: { today: '#main g.dim.k-image', existing: '#main g.dim.k-image', 'with': '#main g.dim.k-image' },
    perf: { today: '#main g.dim.k-perf', existing: '#main g.dim.k-perf', 'with': '#main g.dim.k-perf' },
    deny: { today: '#main g.dim.k-deny', existing: '#main g.dim.k-deny', 'with': null },
    local: { today: '#main g.dim.k-conn, #main g.dim.k-other', existing: '#main g.dim.k-decl:not(.k-deny)', 'with': '#main g.dim.k-decl:not(.k-deny)' },
    port: { today: '#main g.dim:not(.k-app)', existing: '#main g.dim.k-app, #main g.dim.k-decl:not(.k-deny)', 'with': '#main g.dim.k-app, #main g.dim.k-decl:not(.k-deny)' }
  };
  var lens = null;

  function state() { return sheet.getAttribute('data-state'); }
  function inState(c) {
    if (c.closest('.st-with')) { return state() === 'with'; }
    if (c.closest('.st-today')) { return state() === 'today'; }
    if (c.closest('.st-existing')) { return state() === 'existing'; }
    return true;
  }
  function lifted(c) { return c.classList.contains('lifted'); }
  function setLift(c, on) { c.classList.toggle('lifted', on); c.setAttribute('aria-pressed', on ? 'true' : 'false'); }
  function tally() {
    // A page may have any of these count lines, or none.
    var t = document.getElementById('tally-today'), w = document.getElementById('tally-with'), k = document.getElementById('tally-existing');
    function put(el, text) { if (el) { el.textContent = text; } }
    if (!lens) {
      put(k, 'choose one on the right to see what a library covers and what it does not');
      put(t, 'choose a cost on the right to see its copies');
      put(w, 'choose one on the right to see where it lives now');
      return;
    }
    var sel = MATCH[lens][state()], n = 0;
    if (sel) {
      Array.prototype.forEach.call(sheet.querySelectorAll(sel), function (e) { if (inState(e)) { n++; } });
    }
    put(k, n + ' parts light up. A dark edge means a library does the work; every one is still set in each app.');
    put(t, n ? n + ' places hold it, across the 3 apps drawn. Multiply by the fleet.' : 'nothing marks it today: that is the problem');
    put(w, sel ? (n + (n === 1 ? ' place holds it' : ' places hold it') + (lens === 'local' || lens === 'port' ? ', one per app, generated or read by tools' : ', each once, under every app')) : 'one line, enforced by the host');
  }
  function refresh() {
    var n = 0, total = 0, want = {};
    covers.forEach(function (c) {
      if (!inState(c) && !c.classList.contains('st-with') && !c.classList.contains('st-today')) { return; }
      if (c.classList.contains('st-with') && state() !== 'with') { return; }
      if (c.classList.contains('st-today') && state() !== 'today') { return; }
      if (c.classList.contains('st-with') && state() === 'existing') { return; }
      total++;
      if (lifted(c)) { n++; (c.getAttribute('data-notes') || '').split(' ').forEach(function (k) { if (k) { want[k] = true; } }); }
    });
    if (lens) { want[lens] = true; }
    if (state() === 'existing') { want.existing = true; }
    var cEl = document.getElementById('count'), tEl = document.getElementById('total'), none = document.getElementById('nonotes');
    if (cEl) { cEl.textContent = n; }
    if (tEl) { tEl.textContent = total; }
    var any = false;
    noteEls.forEach(function (li) { var on = !!want[li.getAttribute('data-n')]; li.hidden = !on; any = any || on; });
    if (none) { none.hidden = any; }
    tally();
  }
  function applyLens() {
    lensButtons.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-lens') === lens ? 'true' : 'false'); });
    lensRows.forEach(function (r) {
      var on = r.getAttribute('data-lens') === lens;
      r.classList.toggle('on', on); r.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    if (!lens) { sheet.removeAttribute('data-lens'); refresh(); return; }
    sheet.setAttribute('data-lens', lens);
    var ids = LIFT[lens][state()] || [];
    covers.forEach(function (c) { setLift(c, ids.indexOf(c.getAttribute('data-cover')) !== -1); });
    refresh();
  }
  function setState(s) {
    sheet.setAttribute('data-state', s);
    stateButtons.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-state-btn') === s ? 'true' : 'false'); });
    if (lens) { applyLens(); } else { refresh(); }
  }
  function pick(name) { lens = (lens === name) ? null : name; applyLens(); remember(); }

  covers.forEach(function (c) {
    function toggle() { setLift(c, !lifted(c)); refresh(); }
    c.addEventListener('click', toggle);
    c.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); } });
  });
  stateButtons.forEach(function (b) { b.addEventListener('click', function () { setState(b.getAttribute('data-state-btn')); remember(); }); });
  lensButtons.forEach(function (b) { b.addEventListener('click', function () { pick(b.getAttribute('data-lens')); }); });
  lensRows.forEach(function (r) {
    r.addEventListener('click', function () { pick(r.getAttribute('data-lens')); });
    r.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(r.getAttribute('data-lens')); } });
  });
  var liftAll = document.getElementById('liftall'), coverAll = document.getElementById('coverall');
  if (liftAll) { liftAll.addEventListener('click', function () { covers.forEach(function (c) { setLift(c, true); }); refresh(); }); }
  if (coverAll) { coverAll.addEventListener('click', function () { covers.forEach(function (c) { setLift(c, false); }); lens = null; applyLens(); }); }

  // The link's #name picks what opens. In order: a state (#today), a state and a lens (#existing-conn),
  // a lens alone on a page with no states (#conn), or the id of any element on the page (#resources).
  function isState(name) { return stateButtons.some(function (b) { return b.getAttribute('data-state-btn') === name; }); }
  function route() {
    var raw = (location.hash || '').replace('#', '');
    var h = raw.split('-');
    if (isState(h[0])) {
      sheet.setAttribute('data-state', h[0]);
      stateButtons.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-state-btn') === h[0] ? 'true' : 'false'); });
      lens = (h[1] && LIFT[h[1]]) ? h[1] : null;
      applyLens();
      return;
    }
    if (LIFT[raw] && sheet.querySelector('[data-lens="' + raw + '"]')) { lens = raw; applyLens(); return; }
    var el = raw ? document.getElementById(raw) : null;
    if (el && el.scrollIntoView) { el.scrollIntoView(); }
    refresh();
  }
  // Keep the link in step with what is showing, so a copied link reopens the same view.
  function remember() {
    var want = stateButtons.length ? '#' + state() + (lens ? '-' + lens : '') : (lens ? '#' + lens : '');
    if (location.hash === want) { return; }
    try { history.replaceState(null, '', want || (location.pathname + location.search)); } catch (e) { if (want) { location.hash = want; } }
  }
  window.addEventListener('hashchange', route);
  route();
})();
