---
name: warp-carousel
description: Add the Warp Carousel (WebGL ring of stat cards with a wide-lens edge flare) to a project or a quick preview page. Use when Mike says "warp carousel", "pasang warp carousel", or asks for that 3D spinning stat-card carousel.
---

# Warp Carousel

A WebGL2 stat-card carousel: four mesh-gradient cards ride a ring, spin on autoplay (two cards per turn, the one in between whips past), and stretch into a chromatic "wide lens" flare at the left and right edges. Glows on the top and bottom edges take the colour of the facing card. It has a Canvas 2D fallback when WebGL2 is missing, a cross-fade under `prefers-reduced-motion`, drag/click/arrow-key control, and a live region for screen readers.

Component by Louis Studios. Keep the attribution comment at the top of the file.

## Files in this skill

- `assets/warp-carousel.tsx`: the component, already repaired (see "Pasted copies break" below). Copy it as is.
- `assets/warp-carousel-demo.tsx`: the full-screen demo from the original source.
- `scripts/build_preview.sh`: builds one self-contained HTML page (React and the Inter font inlined) to publish as an artifact or open locally.

## Step 1: pick the target

Ask nothing if the context already says it. Otherwise look at the project:

| Project | What to do |
|---|---|
| Next.js / React with shadcn (`components.json`) | Step 2 |
| React without shadcn (Vite, CRA, Remix) | Step 2, but place the file under the project's components folder and adjust the import path |
| No project, or "just show me" / a portfolio preview | Step 4 (preview page) |

If the project lacks shadcn structure, Tailwind or TypeScript, the component still works: it only needs React 18+ and TypeScript (or strip the types). Mention that `npx shadcn@latest init` sets up `components/ui`, `lib/utils.ts` and the `@/` alias, which is why shadcn components land in `components/ui`. If `ui.shadcn.com` is unreachable from the sandbox, write `components.json` and `lib/utils.ts` (the `cn` helper with `clsx` + `tailwind-merge`) by hand; the result is the same.

## Step 2: install into a React project

1. Copy `assets/warp-carousel.tsx` to `components/ui/warp-carousel.tsx` (or the project's `ui` alias path from `components.json`).
2. No npm dependencies beyond React. No images, no icons.
3. Font: the card text is painted on a canvas with `"Inter"` at weights 300, 400 and 500. Load it, or the cards fall back to the system font:
   - Next.js: `npm i @fontsource/inter`, then in `app/layout.tsx` import `@fontsource/inter/300.css`, `400.css`, `500.css`. This avoids `next/font/google`, which fails in sandboxes without Google Fonts access. `next/font/google` with `Inter({ weight: ["300","400","500"] })` also works on a normal machine, but then pass `font={inter.style.fontFamily}`.
   - Vite / plain React: same `@fontsource/inter` imports in the entry file.
4. The file starts with `"use client"`, so it can be used from a Next.js server component page directly.
5. Use it (the demo shows the full-screen version):

```tsx
import { WarpCarousel } from "@/components/ui/warp-carousel";

<section className="relative h-[80vh] min-h-[420px] w-full">
  <WarpCarousel style={{ width: "100%", height: "100%" }} />
</section>
```

6. Verify: `npx tsc --noEmit` and `npm run build`. If Mike wants to see it, also do Step 4.

## Step 3: customise

Props (all optional):

| Prop | Default | Notes |
|---|---|---|
| `cards` | 4 built-in cards | `WarpCard[]`. Four is the designed count; fewer are repeated to fill the ring |
| `autoplay` | `true` | |
| `interval` | `3.6667` | Seconds between spins. Longer only stretches the slow tail |
| `step` | `2` | Cards per autoplay spin. `1` turns one at a time |
| `background` | `#f0f0f0` | Stage colour. Works on dark too (e.g. `#101014`) |
| `glow` | per card | One colour for all top/bottom glows |
| `warp` | `1` | Edge flare strength 0–1. `0` turns the lens off |
| `font` | Inter stack | Font stack for card text |
| `index` / `defaultIndex` / `onIndexChange` | | Controlled or uncontrolled front card. `onIndexChange` gets an index modulo the real card count |
| `seconds` | | Freezes at that autoplay time. For stills, tests and mockup screenshots |
| `ariaLabel`, `className`, `style` | | Root fills its container; falls back to 5:4; never shorter than 420px |

`WarpCard`:

```ts
{
  title: "Orders shipped\ntoday",   // two lines, split on \n
  value: "84",                       // big numeral
  unit: "%",                         // superscript after the numeral
  footer: "Warehouse A",             // bottom-left label
  detail: "slider" | "ring" | "wave" | "cross" | "none",
  labels: ["Slow", "Fast"],          // slider: two ends; cross: [pill, badge, badge]
  numeral: ["#3ad2ff", "#8cf6ff"],   // numeral gradient left → right
  accent: "#7fe8ff",                 // slider knob glow, wave marker, ring ticks
  glow: "#12b0e8",                   // edge glow while this card faces front
  mesh: ["#021142", "#0d66e7", "#30afff", "#000416"],
}
```

- `mesh` is a 6 × 7 grid read row by row from the top left (42 colours), smoothed by a B-spline. Fewer colours are spread evenly, so 4–8 hand-picked stops are fine for new cards. Keep the darkest stop near the middle or bottom so white text reads.
- `slider` places its knob from `value` as a percentage, so use it for 0–100 values.
- `cross` draws a faint ghost numeral of `value − 8` behind the main one.
- Two cards look best when they differ strongly in hue, since only one faces front at a time.

Interaction is built in: drag to spin with a spring, click a side card to step to it, arrow keys when focused. Hidden tabs and off-screen carousels pause themselves.

## Step 4: preview page or artifact

```bash
bash <skill>/scripts/build_preview.sh /path/out/index.html [cards.json] [background] [credit]
```

- `cards.json`: optional JSON array of `WarpCard`; omit for the default cards.
- `background`: default `#efefef`.
- `credit`: footer text, default `© Michael C` (every site built for Mike carries it); pass `""` for none.
- Needs npm registry access (installs react, react-dom, @fontsource/inter and esbuild into a temp folder). Output is ~350 KB with no external requests, so it passes the artifact content policy.

Then publish the file as a hand-built artifact, or send it. To check it, screenshot with Playwright Chromium launched with `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`; "GPU stall due to ReadPixels" console warnings are harmless. A frame captured mid-spin shows mirrored card backs on the side cards: that is the design, not a bug.

## Gotchas

- **Pasted copies break.** When the component is copied from a chat or a 21st.dev prompt, every `"\n"` inside strings tends to become a real line break, in the four default card titles, in `title.split("\n")` and in `title.replace("\n", " ")`. The file in `assets/` is already fixed; if Mike pastes a fresh copy, repair those seven spots before building.
- The root needs a height from its parent (or it uses 5:4 with a 420px minimum). Inside a flex column, give the wrapper an explicit height.
- One carousel = one WebGL2 context. Several on one page work, but browsers cap contexts at around 16.
- Do not mount it inside `display:none`; the ResizeObserver will size it to 2×2 until shown. Use `visibility:hidden` or mount on show.
- Server rendering is fine (`"use client"`, browser APIs only inside effects).
