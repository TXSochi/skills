---
name: "scroll-flythrough"
description: "Add a scroll-scrubbed camera fly-through (frame-sequence on canvas, GSAP ScrollTrigger + Lenis) with chapter overlays, rail and finale to any website, any theme."
---

# Scroll fly-through effect

This skill adds one reusable effect to a website. The effect works for any theme or industry (product, travel, automotive, museum, portfolio, game, and so on). It does not decide the content, colours or brand. Those come from the project, or from the user's own design system skill when one applies.

What the effect does:
- The user scrolls and one continuous camera moves through a scene.
- Scrolling up plays the movement backwards.
- Text chapters appear at set points along the path.
- A chapter rail shows progress.
- A finale closes the sequence.

## 1. Frames (the source of the motion)

- Use ONE continuous camera path in ONE scene. Do not join separate AI clips, because the seams show as morphing.
- Make about 200 to 300 frames. 16:9 at 1024×576 is the minimum. Use 1920×1080 when a GPU is available.
- Where the frames come from, in order of preference:
  1. A 3D render. Use Blender Cycles; a procedural scene is fine when there are no assets. Key the camera position and target, then interpolate smoothly (PCHIP or Bezier).
  2. A single continuous video. Extract frames with `ffmpeg -i in.mp4 -vf fps=30,scale=1280:-2 f_%04d.png`.
  3. A video-generation model, only as one continuous shot.
- Export to WebP at quality 85 to 92 (about 30 KB per frame at 1024 px). Name the files `f_0000.webp` and upward. A light unsharp mask helps.
- Composition rule: keep the main subject in the centre third of every frame. A cover-crop on a portrait phone shows only the middle 45% or so. If the subject cannot stay centred, also render a 9:16 sequence for mobile.
- Optional: let something change over time along the path, such as light, season, assembly stage or data. Drive any HUD readout from the same keys as that change.

## 2. Structure

```html
<section id="journey" class="journey">            <!-- tall: 1000vh desktop, ~820vh mobile -->
  <div class="journey__stage">                     <!-- position: sticky; top:0; height:100svh; overflow:hidden; isolation:isolate -->
    <div class="journey__scene" id="scene">        <!-- clip-path target for the finale -->
      <canvas id="seq"></canvas>
      <div class="journey__shade"></div>          <!-- static gradients + static grain -->
      <article class="chapter">…</article> ×N      <!-- absolute overlays on a 12-col grid -->
    </div>
    <div class="hud">clock/readout · chapter label · rail · scroll cue</div>
    <div class="finale">wordmark letters + tag</div>  <!-- z-index:-1, revealed by the collapse -->
  </div>
</section>
```

Stack: GSAP 3 and ScrollTrigger, plus Lenis. Lenis is driven from `gsap.ticker`: call `lenis.on('scroll', ScrollTrigger.update)` and `gsap.ticker.lagSmoothing(0)`. The effect works in vanilla JS and in Next.js. In Next.js, wrap it in a client component and clean it up on unmount.

## 3. Canvas player (required behaviours)

Loading:
1. First pass: load every 16th frame. When that pass finishes, resolve `ready`.
2. After that, always load the missing frame nearest the current index next. Use `d = i >= cur ? i - cur : (cur - i) * 1.6` so frames ahead of the viewer win. Run 4 workers.

Decoding:
- Decode each frame with `createImageBitmap`.
- On mobile, resize the bitmap to 768 px and keep only every 3rd frame.

Drawing (`render(f)`):
- Find the nearest loaded frames below and above `f`.
- Draw the lower one with "cover" scaling.
- Draw the upper one over it with `globalAlpha = fractional distance`.
- Redraw only when the index changes.

Resolution cap:
- `cover = max(cw/srcW, ch/srcH)`.
- `k = clamp(1.25/cover, 0.5, min(dpr, 1.5))`.
- `canvas.width = cw*k` and `canvas.height = ch*k`. The compositor does the final upscale.

API: expose `{ ready, onProgress(fn), set(frameFloat) }`. The preloader waits for `ready` or 6 s, whichever comes first.

Optional `frameStep: 2` setting: publish only the even frames, at half the weight.

## 4. Master timeline

```js
const F = 300, D = F + 84;            // camera units + finale units
const tl = gsap.timeline({ defaults:{ ease:'none' }, onUpdate: updateHud,
  scrollTrigger:{ trigger:'#journey', start:'top top', end:'bottom bottom', scrub: reduce ? true : 0.5 } });
tl.to(state, { frame:F, duration:F, onUpdate:()=>seq.set(state.frame) }, 0);
// chapters: config [{name,start,end}] in frame units
tl.fromTo(el,{autoAlpha:0,y:48},{autoAlpha:1,y:0,duration:12,ease:'power2.out',immediateRender:false}, c.start+4);
tl.to(el,{autoAlpha:0,y:-36,duration:10,ease:'power2.in'}, c.end-13);
// accent: split headline halves drift apart
tl.fromTo('.split__a',{xPercent:10},{xPercent:-24,duration:len},start);
tl.fromTo('.split__b',{xPercent:-10},{xPercent:24,duration:len},start);
// finale
tl.to('.hud',{autoAlpha:0,duration:8},F);
tl.to('#scene',{clipPath:'inset(49.7% 0% 49.7% 0%)',duration:24,ease:'power3.inOut'},F+2);
tl.to('#scene',{clipPath:'inset(49.7% 50% 49.7% 50%)',duration:12,ease:'power2.in'},F+26);
tl.fromTo('.finale__mark span',{autoAlpha:0,yPercent:40,filter:'blur(16px)'},{autoAlpha:1,yPercent:0,filter:'blur(0px)',stagger:3,duration:14,ease:'power3.out',immediateRender:false},F+32);
```

The hero overlay is visible on load and leaves between units 4 and 20. The other chapters start with `opacity:0; visibility:hidden` under a `.js` class.

Add a helper `scrollToJourneyFrame(f)`:
- It maps a frame to a scroll position with `st.start + (st.end - st.start) * f / D`.
- It scrolls there with Lenis. The duration is `clamp(travel/90, 0.9, 2.6)` seconds.

## 5. HUD and chapter rail

Rail:
- A `<nav aria-label="… chapters">` holding one `<button>` per chapter.
- Each segment's `flex-grow` equals the chapter's length. Set this in CSS with `nth-child`, not inline styles.
- Inside each segment, a fill bar uses `scaleX(progress within chapter)`.
- Mark the current chapter with `aria-current="step"`.
- Hovering a segment shows its name in the label at reduced opacity. Clicking it calls `scrollToJourneyFrame(start + 18)`.

Label:
- Format: `NN NAME / total`.
- On chapter change, roll it with `fromTo(yPercent: ±100 → 0)` inside an `overflow:hidden` wrapper.

Readout (optional): a clock or data value interpolated from the frame. Write the text only when it changes.

Scroll cue: fades out after frame 2.

Layout:
- Desktop: readout in columns 1–3, label and rail in columns 5–8, cue in columns 10–12. All bottom-aligned.
- Tablet: label and rail in columns 4–9.
- Mobile: row 1 is the label on the left and the readout on the right. Row 2 is the rail at full width. The cue is hidden.

## 6. Nav companion (optional, theme-neutral)

- Wordmark on the left.
- A compact glass pill in the centre, with a sliding indicator that moves to the active section and to the hovered link.
- One solid CTA on the right.
- The nav hides on scroll down when more than 6 px past y = 120, and returns on scroll up or on focus.
- On light sections, a light variant is set with ScrollTrigger `toggleClass`.

## 7. Performance rules (non-negotiable)

- Never animate `filter: blur()` on full-screen overlays. The only exception is small elements such as the finale letters.
- No animated layers, oversized layers or `mix-blend-mode` layers over the canvas. Grain must be static, viewport-sized and at normal opacity, around 0.05.
- Use `backdrop-filter` only on small UI (nav pill, cards, buttons), never full-width over the canvas.
- Give the overlays `will-change: transform, opacity`. Animate only transform, opacity and clip-path.
- Use one smoothing layer: Lenis `lerp ≈ 0.1` with `scrub ≈ 0.5`. Never Lenis plus a high scrub.
- Target 60 fps while wheel-scrolling the hero.

## 8. Responsive and accessibility

- The journey is about 1000vh on desktop and about 820vh on mobile. Use 100svh and pad with `max(gutter, env(safe-area-inset-*))`.
- Mobile: single-column overlays sit low, use a hamburger with a glass sheet, and load every 3rd frame at 768 px. If `deviceMemory < 4`, use every 2nd frame.
- `prefers-reduced-motion`: no Lenis, `scrub: true`, no y offsets or blur. Fades only.
- The rail and the nav are keyboard-usable with visible focus. Decorative HUD parts get `aria-hidden`.
- Primary CTAs must be reachable without scrolling the whole journey.

## 9. Verify before delivering

1. **Frame-timing test.** Write a Playwright script that measures rAF intervals while wheel-scrolling the hero, using `mouse.wheel(0,60)` every 33 ms for 2 s.
   - Report the median, the p95, and the percentage of frames over 33 ms.
   - Run it again with the grain, glass and blur disabled to find the costly layers.
2. **Screenshots.** Capture timeline units for each chapter, plus the collapse and the wordmark, at 1440×900 and 390×844.
   - Check that horizontal overflow is 0 and that the console has no errors.
   - Serve the CDN scripts locally if the sandbox blocks them.
3. **Portrait framing.** Check that the subject stays visible on a portrait phone.
4. **Deliverables.** Deliver a live preview and a zip. The zip contains the site, the render or extraction script, and a README covering:
   - how the animation works
   - the performance notes
   - the responsive behaviour