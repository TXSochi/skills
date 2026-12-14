{
  // Copy buttons
  const copy = async (text) => {
    try { await navigator.clipboard.writeText(text); return true; }
    catch {
      const t = document.createElement('textarea'); t.value = text; t.setAttribute('readonly', ''); t.style.position = 'fixed'; t.style.opacity = '0';
      document.body.appendChild(t); t.select(); let ok = false; try { ok = document.execCommand('copy'); } catch {} t.remove(); return ok;
    }
  };
  document.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-copy]'); if (!b) return;
    const label = b.textContent; const ok = await copy(b.dataset.copy);
    b.textContent = ok ? 'Copied' : 'Select and copy'; setTimeout(() => { b.textContent = label; }, 1600);
  });

  // Install tabs, remembering the agent across pages
  const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch {} } };
  const tabSets = [...document.querySelectorAll('[data-tabs]')];
  const select = (set, tab, focus) => {
    for (const t of set.querySelectorAll('[role=tab]')) {
      const on = t === tab; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1;
      const p = document.getElementById(t.getAttribute('aria-controls')); if (p) p.hidden = !on;
    }
    if (focus) tab.focus();
  };
  for (const set of tabSets) {
    const tabs = [...set.querySelectorAll('[role=tab]')];
    const saved = store.get('agent'); const first = tabs.find(t => t.id === saved);
    if (first) select(set, first);
    set.addEventListener('click', (e) => { const t = e.target.closest('[role=tab]'); if (!t) return; select(set, t); store.set('agent', t.id); });
    set.addEventListener('keydown', (e) => {
      const i = tabs.indexOf(document.activeElement); if (i < 0) return;
      const j = e.key === 'ArrowRight' ? (i + 1) % tabs.length : e.key === 'ArrowLeft' ? (i - 1 + tabs.length) % tabs.length : e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : -1;
      if (j < 0) return; e.preventDefault(); select(set, tabs[j], true); store.set('agent', tabs[j].id);
    });
  }

  // Index: type, status, category and industry filters plus search, kept in the URL
  const grid = document.querySelector('.grid');
  if (grid) {
    const q = document.getElementById('q');
    const tiles = [...grid.querySelectorAll('.tile')];
    const btns = [...document.querySelectorAll('[data-f]')];
    const empty = document.querySelector('.empty');
    const shownEl = document.getElementById('shown');
    const reset = document.querySelector('.reset');
    const state = { type: 'all', status: 'all', cat: null, ind: null };
    const keys = { type: 'type', status: 'status', cat: 'cat', ind: 'ind' };
    const field = { cat: 'cat', ind: 'ind', status: 'status', type: 'type' };
    const words = () => (q?.value || '').toLowerCase().trim().split(/\s+/).filter(Boolean);
    const match = (t, s, w) =>
      (s.type === 'all' || t.dataset.type === s.type) &&
      (s.status === 'all' || t.dataset.status === s.status) &&
      (!s.cat || t.dataset.cat === s.cat) &&
      (!s.ind || t.dataset.ind === s.ind) &&
      w.every(x => t.dataset.text.includes(x));
    const read = () => {
      const u = new URLSearchParams(location.search);
      for (const k of Object.keys(keys)) { const v = u.get(k); if (v && btns.some(b => b.dataset.f === k && b.dataset.v === v)) state[k] = v; }
      if (q && u.get('q')) q.value = u.get('q');
    };
    const write = () => {
      const u = new URLSearchParams();
      if (state.type !== 'all') u.set('type', state.type);
      if (state.status !== 'all') u.set('status', state.status);
      if (state.cat) u.set('cat', state.cat);
      if (state.ind) u.set('ind', state.ind);
      if (q?.value.trim()) u.set('q', q.value.trim());
      const s = u.toString();
      history.replaceState(null, '', location.pathname + (s ? '?' + s : '') + location.hash);
    };
    const apply = () => {
      const w = words();
      let shown = 0;
      for (const t of tiles) { const ok = match(t, state, w); t.hidden = !ok; if (ok) shown++; }
      for (const b of btns) {
        const f = b.dataset.f, v = b.dataset.v;
        const on = (f === 'cat' || f === 'ind') ? state[f] === v : state[f] === v;
        b.setAttribute('aria-pressed', on);
        // a chip that belongs to the other type hides
        if (b.dataset.for) b.hidden = state.type !== 'all' && b.dataset.for !== state.type;
        const c = b.querySelector('[data-count]');
        if (c) {
          const s2 = { ...state, [f]: (f === 'cat' || f === 'ind') ? v : v };
          const n = tiles.filter(t => match(t, s2, w)).length;
          c.textContent = n;
          if (f === 'cat' || f === 'ind') b.disabled = n === 0 && !on;
        }
      }
      if (shownEl) shownEl.textContent = shown;
      if (empty) empty.hidden = shown > 0;
      if (reset) reset.hidden = state.type === 'all' && state.status === 'all' && !state.cat && !state.ind && !w.length;
      write();
    };
    for (const b of btns) b.addEventListener('click', () => {
      const f = b.dataset.f, v = b.dataset.v;
      if (f === 'cat' || f === 'ind') state[f] = state[f] === v ? null : v;
      else state[f] = v;
      if (f === 'type' && state.cat) { const cb = btns.find(x => x.dataset.f === 'cat' && x.dataset.v === state.cat); if (cb?.dataset.for && v !== 'all' && cb.dataset.for !== v) state.cat = null; }
      if (f === 'type') {  // switching type should not land on an empty grid
        const w = words();
        for (const k of ['ind', 'status']) if (!tiles.some(t => match(t, state, w))) state[k] = k === 'status' ? 'all' : null;
      }
      apply();
    });
    reset?.addEventListener('click', () => { state.type = 'all'; state.status = 'all'; state.cat = null; state.ind = null; if (q) q.value = ''; apply(); });
    q?.addEventListener('input', apply);
    document.addEventListener('keydown', (e) => {
      if (e.key === '/' && q && !/input|textarea|select/i.test(document.activeElement?.tagName || '') && !e.metaKey && !e.ctrlKey) { e.preventDefault(); q.focus(); }
      if (e.key === 'Escape' && document.activeElement === q) { q.value = ''; apply(); q.blur(); }
    });
    read(); apply();
  }

  // Links to the full SKILL.md open it
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href="#skillmd"]'); const d = document.querySelector('#skillmd details');
    if (a && d) d.open = true;
  });

  // Preview band
  const plates = document.querySelector('.plates');
  const step = (dir) => { const card = plates.querySelector('.plate-card'); if (card) plates.scrollBy({ left: dir * (card.offsetWidth + 16), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); };
  if (plates) {
    document.querySelectorAll('[data-scroll]').forEach(b => b.addEventListener('click', () => step(+b.dataset.scroll)));
    plates.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') { e.preventDefault(); step(1); } if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); } });
  }
}
