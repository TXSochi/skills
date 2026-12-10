---
name: "mockup-preview"
description: "Use this skill whenever the user finishes a website, app, or UI project and needs presentation assets: device mockups (desktop/laptop/mobile), a 15-35 second demo GIF/MP4, Behance cover (1400x1050), Dribbble shot (2000x600), or full-page JPG exports of the whole landing page (header to footer, desktop and mobile). Trigger on 'mockup', 'preview', 'cover behance', 'cover dribbble', 'demo video', 'showreel', 'gif demo', 'full page', 'full page jpg', 'export landing page', 'presentation asset', or when a project is done and needs to be showcased."
---

# Mockup Preview Pack

Every project should end with a consistent, polished showcase pack. Deliver all items below unless the user asks for a subset.

## Deliverables

| Asset | Format | Size | Notes |
|---|---|---|---|
| Behance cover | JPG | 1400 x 1050 px (4:3) | Quality 90+ |
| Dribbble shot | JPG | 2000 x 600 px | Quality 90+ |
| Desktop demo | MP4 (60 fps) + GIF | 15-35 seconds (see Video / GIF) | The real page scrolling live, like someone browsing the site. MP4 is primary; GIF is the lightweight fallback |
| Mobile demo | MP4 (60 fps) + GIF | 15-35 seconds (see Video / GIF) | The real mobile layout scrolling live; use a different device animation style per project |
| Full page, desktop | JPG | 1440 px wide, full height (header to footer) | Always delivered; quality 90+ |
| Full page, mobile | JPG | 390 px wide, full height (header to footer) | Only if the project has a mobile/responsive design (see Full-page exports) |

## Composition rules (covers)

- When a cover has 2+ devices (e.g. laptop + phone), keep every device fully inside a safe area. Minimum margin from any edge: 8% of the shorter side (Behance ~84 px, Dribbble ~48 px). Devices must never touch or get cropped by the canvas edge unless the user explicitly asks for a bleed look.
- Keep the gap between devices at least 4% of canvas width. Overlap only slightly and deliberately (a phone overlapping the laptop corner is fine, hugging the edge is not).
- Balance visual weight: larger device offset to one side and smaller device opposite, or a centered pair. Avoid dead space on one half only.
- Dribbble 2000x600 is very wide: use a horizontal arrangement (laptop center/left + phone right, or 3 phones in a row). Never stack vertically.
- Background: soft solid or subtle gradient pulled from the project's palette, soft shadow under devices. No clutter.
- **Text on every mockup (covers, video, GIF) is limited to two things only:** the project name and the credit `@Michael C`. Keep it small and clean, as a thumbnail-style label, for example project name top-left and the credit bottom-left (or both together in one corner), aligned to the same safe margin as the devices.
- **Do NOT add** descriptions, concept lines, taglines, subtitles, product/season labels (like "Puffer Jacket · FW26"), "concept" captions, feature lists, or any other copy around the devices. If the project name itself is stylized as a logo in the design, use the name as it appears in the project.
- Text on the canvas must never overlap or touch the devices and must stay inside the safe margin.
- Screens on covers must show real project screenshots, not placeholders. Render the actual page with Playwright at the correct viewport: desktop 1440x900, mobile 390x844, deviceScaleFactor 2. (Demo videos and GIFs are different: they show the live running page, see "Video / GIF".)

## Device frames

- Build frames with CSS/SVG (rounded body, bezel, notch/dynamic island, laptop base). Keep them generic and clean; do not use or imitate brand logos.
- Clip the screenshot to the frame's screen area with a matching corner radius.

## Video / GIF (15-35 seconds, matched to the product's flow)

**Core rule: the video shows the REAL page running and being scrolled, like a person using the website. Never a screenshot being moved.**
- Forbidden: screenshotting the page (or its sections) into a tall image and sliding or zooming that image inside the device frame; `translateY` on a still image; scrolling that stops for a second or more on each section and then jumps to the next; 30 fps output. This is what made an earlier demo look like "just a picture being scrolled": WebGL, rain/particles, parallax, sticky headers, reveal-on-scroll, hover states and timers were all frozen.
- Required: open the real, current build of the page in Chromium, scroll it for real, and capture every frame from the running page (see "How to render"). Whatever moves on the real site must move in the video.
- If only screenshots exist and there is no runnable page or URL, say so plainly and ask for the project folder or URL. Do not fake a scroll from images.

**Choose the duration from the content, not a fixed number.** Count the key sections/screens/features worth showing (hero, main features, key flows, closing/CTA):
- 15s: simple page or app, about 3-4 key sections/screens.
- 20-25s: medium, about 5-6 key sections/screens or one clear user flow.
- 30-35s: long page or feature-rich product, 7+ sections/screens, or a multi-step flow (onboarding, checkout, dashboard drill-down). 35s is the maximum; if there is more, show the strongest moments only.
- Give each key moment roughly 3-4 seconds so the viewer can actually read it. Never pad with filler or loop the same section just to reach a length.
- State the chosen duration and why in one line when delivering.
- MP4 is always 60 fps (never 30). The GIF is made from the same real frames, keeping every 3rd frame (20 fps), scaled to about 960 px wide and kept under ~15 MB (reduce palette/dimensions if needed).
- Structure: about 1.5-2s intro (the page's own hero animation plays while the device settles in; no scrolling yet), the middle is ONE continuous scroll (plus real interactions if the product is an app) through the key sections in the order of the product's real flow, about 2s rest at the bottom with the page's idle animation still running.

**How to render (live page, deterministic, 60 fps)**

Pass 1 captures the running page frame by frame. Pass 2 composes the scene (background, device, label).

1. Serve the project (local static server from the project folder the user names, or its live URL) and open it in Playwright Chromium. Viewport = the device screen in CSS px: desktop 1440x900, mobile 390x844 (`is_mobile=True`, `has_touch=True`). Use `device_scale_factor=2` (sub-pixel smooth scroll, sharp after downscale); if a heavy WebGL page renders slower than about 1.5 s/frame, drop to 1.5 or 1. Never lower the fps to save time.
2. WebGL in the sandbox needs `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist --hide-scrollbars`. If a canvas comes out blank, check the flags first. If Playwright's own browser is missing, use `executable_path='/usr/bin/google-chrome'`.
3. Virtual clock: `page.clock.install(time=0)` BEFORE `goto`, after load `page.clock.pause_at(1000)`, then `page.clock.run_for(ms)` once per frame. This advances requestAnimationFrame, timers, GSAP/Lenis/ScrollTrigger tickers, Three.js clocks and `performance.now()` by exactly one frame, so a slow sandbox cannot drop frames. `run_for` takes integer ms only: use `t = round((i+1)*1000/60)` and step `t - previous_t` (16 or 17 ms).
4. CSS animations and transitions do NOT follow that clock, so seek them every frame: remember the virtual time each animation from `document.getAnimations()` was first seen, `pause()` it and set `currentTime = now - firstSeen` (skip scroll-timeline animations). Without this, reveal and loop animations run on wall-clock time and drift or snap.
5. Per frame: `run_for`, then scroll to y(t) with `window.scrollTo(0, y)` (sites using Lenis also accept `lenis.scrollTo(y, {immediate: true, force: true})`), then seek animations, then `page.screenshot(type='jpeg', quality=95)` to `frames/f_00000.jpg`. Because the page really scrolls, ScrollTrigger scrubs, sticky/pinned sections, parallax and IntersectionObserver reveals all play for real. Do not add wheel-event smoothing on top: the path below is already smooth.
6. Time it: the script prints s/frame after 20 frames; tell the user the estimate (24 s = 1,440 frames). Run it in the background with progress and poll until it finishes. Never stop partway or deliver fewer frames.
7. If the page is too heavy to render in a reasonable time, reduce the viewport/DSF first. Last resort only: render 30 true fps and interpolate to 60 with `minterpolate`, check text for smearing, and tell the user.

Reference script (tested; adapt it, do not rewrite from scratch):

```python
# live_capture.py  usage: python3 live_capture.py URL FRAMES_DIR --dur 24 [--w 1440 --h 900 --dsf 2] [--mobile] [--lenis] [--keys 0,900,1800]
import argparse, json, os, time
import numpy as np
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('url'); ap.add_argument('out')
ap.add_argument('--w', type=int, default=1440); ap.add_argument('--h', type=int, default=900)
ap.add_argument('--dsf', type=float, default=2); ap.add_argument('--dur', type=float, default=24)
ap.add_argument('--fps', type=int, default=60); ap.add_argument('--lead', type=float, default=1.5)
ap.add_argument('--tail', type=float, default=2.0); ap.add_argument('--keys', default='')
ap.add_argument('--mobile', action='store_true'); ap.add_argument('--lenis', action='store_true')
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)

# CSS animations/transitions ignore Playwright's clock: seek every one to the virtual time.
TICK = """window.__vt=new Map();window.__tick=(now)=>{for(const an of document.getAnimations()){
 if(an.timeline!==document.timeline)continue; if(!__vt.has(an))__vt.set(an,now);
 an.pause(); an.currentTime=now-__vt.get(an);}};"""

def scroll_curve(total, keys, n, vh):
    """Position-domain speed profile: never stops, slows near key sections, eases only at both ends."""
    s = np.linspace(0, total, 4001); x = s / total; sm = lambda v: v*v*(3-2*v)
    ramp = sm(np.clip(x/0.05, 0, 1)) * sm(np.clip((1-x)/0.07, 0, 1))
    bump = np.zeros_like(s)
    for k in [k for k in keys if 0.02*total < k < 0.98*total]:
        bump = np.maximum(bump, np.exp(-((s-k)/(0.35*vh))**2))
    v = np.maximum(0.30, ramp) * (1 - 0.55*bump)
    tau = np.concatenate([[0], np.cumsum(0.5*(1/v[1:] + 1/v[:-1]) * np.diff(s))]); tau /= tau[-1]
    return np.interp(np.linspace(0, 1, n), tau, s)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True,
        args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
              '--ignore-gpu-blocklist', '--hide-scrollbars'])
    pg = b.new_context(viewport={'width': a.w, 'height': a.h}, device_scale_factor=a.dsf,
                       is_mobile=a.mobile, has_touch=a.mobile).new_page()
    pg.clock.install(time=0); pg.goto(a.url, wait_until='load'); pg.evaluate('document.fonts.ready')
    pg.add_script_tag(content=TICK); pg.clock.pause_at(1000)
    total = pg.evaluate('document.documentElement.scrollHeight - innerHeight')
    keys = [float(k) for k in a.keys.split(',') if k] or pg.evaluate(
        "[...document.querySelectorAll('main > section, body > section')].map(e => e.offsetTop)")
    N = int(a.dur * a.fps); L, T = int(a.lead * a.fps), int(a.tail * a.fps)
    print('scroll length %d px, average speed %d px/s (aim 450-1000)' % (total, total / (a.dur - a.lead - a.tail)))
    ys = np.concatenate([np.zeros(L), scroll_curve(total, keys, N - L - T, a.h), np.full(T, total)])
    prev, log, t0 = 0, [], time.time()
    js = ("([y,n])=>{lenis.scrollTo(y,{immediate:true,force:true});__tick(n)}" if a.lenis
          else "([y,n])=>{scrollTo(0,y);__tick(n)}")
    for i in range(N):
        t = round((i + 1) * 1000 / a.fps); pg.clock.run_for(t - prev); prev = t   # integer ms only
        pg.evaluate(js, [float(ys[i]), t]); log.append(pg.evaluate('scrollY'))
        pg.screenshot(path=f'{a.out}/f_{i:05d}.jpg', type='jpeg', quality=95)
        if i == 19:
            spf = (time.time() - t0) / 20
            print('%.2f s/frame -> about %.0f min for %d frames' % (spf, spf * N / 60, N), flush=True)
    json.dump(log, open(f'{a.out}/scroll.json', 'w')); b.close()
```

**Scroll motion (continuous, like a real visit)**
- One continuous scroll from top to bottom, with no per-section "scroll, stop, hold, scroll". Speed comes from a curve, not from holds: it slows to about half of cruise speed near each key section, never to zero, speeds up between them, and eases in only at the very start and out only at the very end (`scroll_curve` in the script).
- Cruise speed 450-1000 css px/s depending on content density. If the script's average speed is outside that range, change the duration (within 15-35 s) or show fewer sections; do not add holds or skip-jumps to compensate.
- The page is never frozen: while scrolling slows or the page rests, the real page keeps animating (hero intro, WebGL, rain, parallax, idle loops). The first 1.5 s the hero plays by itself, and the last 2 s rest on the footer/CTA with its idle animation.
- Keep every frame's scroll step at least 2 css px at DSF 1 (1 px at DSF 2), or sub-pixel snapping shows as stutter.
- App flows with interactions (toggles, mixers, menus, hover cards, forms): inject a small cursor element and move it with eased `page.mouse.move` steps (about 0.5-0.8 s per move), then click so the real UI state changes. Use the 2-4 most important interactions; otherwise keep the scroll continuous.
- Scroll-scrubbed or pinned pages (fly-through, horizontal sections): same method. The page's own scroll length sets the pace, so keep speed constant through the scrubbed part (pass `--keys` with only positions outside it, or `--keys 0` for no slow-downs).

**Pass 2: compose the scene**
- Static device (laptop/browser frame): build `bg.png` (background, project name, `@Michael C`) and `bezel.png` (device body with a transparent rounded hole where the screen is) once, then overlay the captured frames with ffmpeg (SW/SH = screen size, SX/SY = screen position):

```bash
ffmpeg -framerate 60 -i frames/f_%05d.jpg -loop 1 -i bg.png -loop 1 -i bezel.png \
  -filter_complex "[0:v]scale=SW:SH:flags=lanczos[s];[1:v][s]overlay=SX:SY:shortest=1[a];[a][2:v]overlay=0:0:shortest=1,format=yuv420p[v]" \
  -map "[v]" -r 60 -c:v libx264 -preset veryfast -crf 18 -movflags +faststart out.mp4
```

- GIF from the same frames (every 3rd frame, 20 fps):

```bash
ffmpeg -i out.mp4 -vf "select='not(mod(n,3))',setpts=N/(20*TB),scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" -r 20 out.gif
```

- Moving devices (the mobile styles below): build the scene as an HTML page with CSS 3D transforms; for each output frame set the `<img>` inside the device screen to `frames/f_i.jpg` (await `img.decode()`), set every transform from an eased function of time, and screenshot the scene at 1920x1080. The screen content stays the live capture; only the device moves.
- Any camera push-in stays under 6% and eased, never a cut.

**Smooth motion (applies to everything that moves):**
- Render deterministically on a virtual clock (see "How to render"): every frame is a fixed time step (frame time = i / fps), and device/camera moves are computed from an easing function of that time. Never screen-record a live browser in real time (it drops frames and stutters), and never replace the page with a screenshot.
- Every device/camera value animates with easing; no linear jumps, no teleporting. Use ease-in-out or cubic-bezier(.2,.8,.2,1) for device and camera moves. Scroll does NOT use per-section easing: it follows the continuous speed curve in "Scroll motion".
- Scroll between sections as one continuous motion with no holds, never instant jumps or stop-start stutter. Scroll positions must be sub-pixel smooth: render at deviceScaleFactor 2 and downscale. Never fake scrolling by moving a screenshot with transforms.
- Transitions between shots/devices: cross-move or crossfade 0.4-0.8s with overlapping motion. No hard cuts, no flashing, no sudden speed changes.
- Add subtle motion blur or slight overshoot-and-settle on device entrances for a premium feel, without bounce that looks cheap.
- Check smoothness before delivering with "Video QA" below. If a check fails, re-render; do not explain it away.
- Desktop: the live page scrolling continuously inside a laptop/browser frame, optional subtle camera push-in (under 6%, eased).
- Mobile: pick ONE style per project and rotate between projects so they never look identical. The screen inside the phone is always the live 390x844 capture scrolling continuously; the style only changes how the device moves around it. Motion ideas inspired by showreel-style templates (such as Jitter's mobile showreel), built originally:
  1. Floating tilt: phone floats and rotates gently in 3D while the screen scrolls
  2. Multi-phone stagger: 3 phones slide in with offset timing, each showing a different screen
  3. Zoom-through: camera pushes into the screen, content takes over, then pulls back
  4. Orbit/rotate: phone rotates around the Y axis, revealing front and angled views
  5. Carousel swipe: screens swipe left/right across a fixed phone
  Check which style was used on the user's previous project (memory, if available) and choose a different one.
- Easing: ease-in-out / cubic-bezier(.2,.8,.2,1). No abrupt cuts, no flashing.

**Video QA (mandatory before delivering; a failed check means re-render, not an explanation)**

Run `video_qa.py` on the final MP4 and the capture's `scroll.json` (use the same lead/tail seconds as the capture; pass `-` instead of the json if there is no log):

```python
# video_qa.py  usage: python3 video_qa.py out.mp4 [FRAMES_DIR/scroll.json | -] [lead_s=1.5] [tail_s=2.0]
import sys, json, subprocess
import numpy as np
mp4 = sys.argv[1]; log = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and sys.argv[2] != '-' else None
lead = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5; tail = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
from fractions import Fraction
fps = float(Fraction(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
      'stream=r_frame_rate','-of','csv=p=0',mp4], capture_output=True, text=True).stdout.strip()))
W, H = 320, 180
raw = subprocess.run(['ffmpeg','-v','error','-i',mp4,'-vf',f'scale={W}:{H},format=gray','-f','rawvideo','-'],
                     capture_output=True).stdout
g = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16)
d = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))
L, T = int(lead * fps), int(tail * fps); body = d[L:len(d) - T]
run = best = 0
for v in body:
    run = run + 1 if v < 0.02 else 0; best = max(best, run)
static = 100 * (body < 0.02).mean()
fails = []
if fps < 59.9: fails.append('fps %.1f (need 60)' % fps)
if best >= 12: fails.append('frozen stretch of %d frames' % best)
if static > 5: fails.append('%.1f%% frame pairs identical' % static)
print('fps %.1f | pairs %d | identical in scroll window %.1f%% | longest frozen run %d frames' % (fps, len(d), static, best))
if log:
    dy = np.diff(np.array(log, float))[L:len(log) - 1 - T]; cruise = np.median(dy)
    acc = np.abs(np.diff(dy)).max()
    print('scroll px/frame: min %.1f median %.1f max %.1f | max change %.1f (limit %.1f)' % (dy.min(), cruise, dy.max(), acc, .35*cruise))
    if dy.min() < 1: fails.append('scroll nearly stops (min %.1f px/frame)' % dy.min())
    if acc > .35 * cruise: fails.append('scroll speed jumps (%.1f px/frame change)' % acc)
    if dy.max() > 3 * cruise: fails.append('scroll spike')
print('PASS' if not fails else 'FAIL: ' + '; '.join(fails))
```

- It must print PASS: 60 fps, no frozen stretch of 12+ frames inside the scroll window, under 5% identical frame pairs, the scroll never nearly stops, no speed jumps or spikes. (An earlier demo that looked like a scrolled picture measured 30 fps, a 72-frame frozen stretch and about 22% identical frame pairs.)
- Then look: make a contact sheet of 6 consecutive frames from the middle, `ffmpeg -i out.mp4 -vf "select='between(n,600,605)',scale=480:-1,tile=6x1" -frames:v 1 check.png`. The same content must shift by a small, even amount, and live elements (WebGL, rain, parallax) must visibly differ between frames. Also open one frame from a slow-down: it must not be a still image.
- When delivering, state in one line the duration, that it is 60 fps, and that the page was captured live.

## Full-page exports (header to footer)

Export the entire page as one tall JPG: flat, no device frame, no background, no shadow. This is the plain design export for case studies, handoff and client review.

- **Desktop:** viewport 1440 wide, deviceScaleFactor 2 (final image 2880 px wide), Playwright `page.screenshot(full_page=True)`.
- **Mobile:** viewport 390 wide, deviceScaleFactor 2 (final image 780 px wide), `is_mobile=True` and `has_touch=True` so the responsive/mobile layout really loads. Export it whenever the project has a mobile design, i.e. a responsive layout, a separate mobile view, or mobile screens/frames supplied by the user. If the project is desktop-only, skip it and say so in one line.
- **Scroll first:** many pages reveal content on scroll (lazy images, fade-ins, IntersectionObserver). Before capturing, scroll the whole page top to bottom in steps, wait for images/fonts (`networkidle` plus a short delay), then scroll back to top and capture. Check that no section is blank or half-faded. If needed, disable reveal animations or force their final state via injected CSS, only for the capture.
- **Sticky/fixed elements:** a fixed navbar should appear once at the top, not repeated in the middle. If it repeats, set fixed/sticky elements to `position: absolute` for the capture, or capture in sections and stitch.
- **Pinned/3D/WebGL pages** (scroll-pinned canvas, Three.js scenes, horizontal scroll sections): `full_page` capture often comes out wrong or blank. Fall back to capturing the page in viewport-sized steps at each scroll position and stitching them vertically with Pillow, trimming overlap and repeated fixed elements. Tell the user the result is a stitched capture of the pinned sections.
- **Very tall pages:** JPG supports at most 65,535 px in height. If the final image would be taller, split it into numbered parts (`-part1`, `-part2`) at clean section boundaries, never mid-text. Keep each file under ~20 MB (lower quality to 85 if needed).
- **Verify:** header at the very top, footer at the very bottom, width exactly 2880 (desktop) / 780 (mobile), nothing cut off, no duplicated navbar. Open and look at the images before delivering.
- If the user wants the standard 1x size instead of the 2x retina export, use deviceScaleFactor 1 (1440 / 390 px wide).

## Production pipeline

1. Run the project locally (from the project folder the user names) or open its live URL, always the latest build. Capture screenshots/frames from that running page with Playwright; never recreate the page or reuse old screenshots.
2. Compose covers as HTML/CSS (device frame + screenshot + background) at the exact target size, screenshot to PNG, convert to JPG (quality 90+) with Pillow or ffmpeg.
3. For video: first decide the duration (15-35s) from the product's flow, then capture the live page frame by frame at 60 fps on the virtual clock (pass 1, `live_capture.py`), compose the frames into the device scene (pass 2), and encode with ffmpeg: MP4 `-c:v libx264 -pix_fmt yuv420p -crf 18 -r 60`; GIF from every 3rd frame via palettegen/paletteuse. Run "Video QA" before delivering.
4. Export the full-page JPGs (desktop, and mobile if a mobile design exists) following "Full-page exports".
5. Verify before delivering: exact pixel dimensions, duration matches the chosen length (15-35s), 60 fps, "Video QA" printed PASS (no frozen stretches, no stop-start scroll, live content moving), margins on multi-device covers, full-page images complete from header to footer, file sizes. Open the outputs and look at them.
6. Deliver with SendUserFile using clear names: `projectname-behance-1400x1050.jpg`, `projectname-dribbble-2000x600.jpg`, `projectname-desktop-demo.mp4`, `projectname-mobile-demo.mp4` (+ .gif), `projectname-fullpage-desktop.jpg`, `projectname-fullpage-mobile.jpg` (+ `-part1`, `-part2` if split).

## Limitations

- Needs Playwright and ffmpeg in the sandbox; check and install if missing (system Chrome at `/usr/bin/google-chrome` works when Playwright's own browser is absent). If the live site blocks capture or is unreachable, ask the user for the project files or URL. A live-scroll demo cannot be made from screenshots alone: say so plainly instead of sliding an image.
- Never copy a third-party template's exact design; take the motion idea and build it originally.