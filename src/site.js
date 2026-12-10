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

  // Index filter and search
  const q = document.getElementById('q');
  const chips = [...document.querySelectorAll('.chip')];
  const rows = [...document.querySelectorAll('.row')];
  const groups = [...document.querySelectorAll('.group')];
  const empty = document.querySelector('.empty');
  let cat = 'all';
  const apply = () => {
    const words = (q?.value || '').toLowerCase().trim().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const r of rows) {
      const ok = (cat === 'all' || r.dataset.cat === cat) && words.every(w => r.dataset.text.includes(w));
      r.hidden = !ok; if (ok) shown++;
    }
    for (const g of groups) g.hidden = !g.querySelector('.row:not([hidden])');
    if (empty) empty.hidden = shown > 0;
  };
  for (const c of chips) c.addEventListener('click', () => {
    cat = c.dataset.cat; for (const o of chips) o.setAttribute('aria-pressed', o === c); apply();
  });
  q?.addEventListener('input', apply);
  document.addEventListener('keydown', (e) => {
    if (e.key === '/' && q && !/input|textarea|select/i.test(document.activeElement?.tagName || '') && !e.metaKey && !e.ctrlKey) { e.preventDefault(); q.focus(); }
    if (e.key === 'Escape' && document.activeElement === q) { q.value = ''; apply(); q.blur(); }
  });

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
