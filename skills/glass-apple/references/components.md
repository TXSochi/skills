# glass-apple component patterns

Include once per page:

```html
<link rel="stylesheet" href="glass-apple.css">
<script src="glass-apple.js" defer></script>
<body class="ga-root">
```

Make interactive glass respond to the pointer by adding `ga-interactive` to the element.

## Page structure

```html
<div class="ga-backdrop">…rich content layer: imagery, gradients, cards…</div>
<header class="ga-glass ga-bar ga-interactive" style="position:fixed;top:14px;left:50%;transform:translateX(-50%)"> … </header>
<main> content scrolls beneath; add .ga-edge-top under the header </main>
<footer>© <your credit></footer>
```

Fixed glass bars must leave room: add top padding to the first content block equal to bar height + gap.

## Buttons

```html
<button class="ga-glass ga-btn ga-interactive">Learn more</button>
<button class="ga-glass ga-glass--tint ga-btn ga-btn--prominent ga-interactive">Get started</button>
<button class="ga-glass ga-btn ga-iconbtn ga-interactive" aria-label="Share"><svg>…</svg></button>
```

One tinted button per view. Use `ga-btn--lg` for hero CTAs.

## Navigation

```html
<nav class="ga-glass ga-bar" aria-label="Main">
  <a href="#work" aria-current="page">Work</a><a href="#about">About</a><a href="#contact">Contact</a>
</nav>
```

Mobile bottom tab bar (minimizes on scroll with the JS helper):

```html
<nav class="ga-glass ga-tabbar" aria-label="Main">
  <button class="ga-tab" aria-selected="true"><svg>…</svg><span>Home</span></button> …
</nav>
```

## Group (shared surface)

```html
<div class="ga-glass ga-group">
  <button class="ga-tab ga-iconbtn" aria-label="Undo">…</button>
  <button class="ga-tab ga-iconbtn" aria-label="Redo">…</button>
</div>
<div class="ga-group ga-glass--split"> two separate .ga-glass children, 8px apart </div>
```

## Segmented control

```html
<div class="ga-segmented" role="group" aria-label="Filter">
  <span class="ga-thumb ga-glass"></span>
  <button aria-pressed="true">All</button><button aria-pressed="false">Web</button><button aria-pressed="false">App</button>
</div>
```

Listen with `seg.addEventListener('ga-change', e => e.detail)`.

## Toggle, slider, search

```html
<input class="ga-toggle" type="checkbox" role="switch" aria-label="Dark mode">
<input class="ga-slider" type="range" min="0" max="100" value="60" aria-label="Volume">
<label class="ga-glass ga-search"><svg>…</svg><input type="search" placeholder="Search"></label>
```

## Containers

```html
<section class="ga-glass ga-sheet" role="dialog" aria-modal="true" aria-label="Contact">…</section>
<div class="ga-glass ga-menu" role="menu"><div role="menuitem">Copy link</div>…</div>
<aside class="ga-glass ga-sidebar">…</aside>
```

Content-layer card (NOT glass):

```html
<article class="ga-material-regular" style="padding:20px">…</article>
<div class="ga-list"><div>Row</div><div>Row</div></div>
```

## Dark mode

Automatic from `prefers-color-scheme`. Force with `<html data-theme="dark">` or `data-theme="light"`.

## Optional refraction (Chromium only)

```html
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <filter id="ga-lens" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.008 0.012" numOctaves="2" seed="3" result="n"/>
    <feGaussianBlur in="n" stdDeviation="6" result="s"/>
    <feDisplacementMap in="SourceGraphic" in2="s" scale="26" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
</svg>
```

```css
@supports (backdrop-filter: url(#ga-lens)) and (not (-webkit-hyphens: none)) {
  .ga-refract { backdrop-filter: url(#ga-lens) blur(10px) saturate(1.8); }
}
```

Safari and Firefox ignore `url()` in `backdrop-filter`; the regular blur remains. Never depend on it.
