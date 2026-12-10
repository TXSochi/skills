/* glass-apple.js — tiny helpers. No dependencies. Optional: the CSS works without it. */
(function () {
  /* 1. Pointer light on interactive glass */
  document.addEventListener('pointermove', function (e) {
    var el = e.target.closest && e.target.closest('.ga-interactive');
    if (!el) return;
    var r = el.getBoundingClientRect();
    el.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    el.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }, { passive: true });

  /* 2. Segmented control: <div class="ga-segmented"><span class="ga-thumb ga-glass"></span><button aria-pressed="true">…</button>…</div> */
  function place(seg) {
    var thumb = seg.querySelector('.ga-thumb');
    var on = seg.querySelector('button[aria-pressed="true"]');
    if (!thumb || !on) return;
    thumb.style.width = on.offsetWidth + 'px';
    thumb.style.transform = 'translateX(' + on.offsetLeft + 'px)';
  }
  document.querySelectorAll('.ga-segmented').forEach(function (seg) {
    place(seg);
    seg.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      seg.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      place(seg);
      seg.dispatchEvent(new CustomEvent('ga-change', { detail: b.dataset.value || b.textContent.trim(), bubbles: true }));
    });
    window.addEventListener('resize', function () { place(seg); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { place(seg); });
  });

  /* 3. Tab bar minimizes while scrolling down, expands scrolling up (iOS tabBarMinimizeBehavior) */
  var bar = document.querySelector('.ga-tabbar');
  if (bar) {
    var last = window.scrollY;
    window.addEventListener('scroll', function () {
      var y = window.scrollY, d = y - last;
      if (Math.abs(d) < 8) return;
      bar.classList.toggle('is-min', d > 0 && y > 80);
      last = y;
    }, { passive: true });
  }

  /* 4. Slider fill: <input class="ga-slider" type="range"> */
  document.querySelectorAll('.ga-slider').forEach(function (s) {
    function f() { s.style.setProperty('--ga-fill', ((s.value - s.min) / (s.max - s.min) * 100) + '%'); }
    s.addEventListener('input', f); f();
  });
})();
