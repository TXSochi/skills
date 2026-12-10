---
name: glass-apple
description: Apply Apple's Liquid Glass design language (iOS 26 / macOS 26 "glass kaca" look) to web, webapp, mobile-web and SwiftUI projects. Use when the user says "glass-apple", "liquid glass", "glass ala Apple", "iOS glass", "kaca", or asks for translucent, frosted, floating Apple-style navigation, tab bars, toolbars, sheets, or controls.
---

# glass-apple — Apple Liquid Glass for web and apps

Reply in the user's language (often Indonesian). Code, class names and tokens stay in English.

Liquid Glass is Apple's material for the **functional layer** (navigation and controls) that floats above content and lets that content show through. It has **no web API**: on the web you approximate it with `backdrop-filter`, a specular rim, interactive light and spring motion. For native SwiftUI/UIKit/AppKit use the real APIs (see `references/native.md`). Never claim the web version is pixel-identical to the system material; say it is a faithful approximation.

Official sources (verify when in doubt, they change):
- https://developer.apple.com/documentation/technologyoverviews/liquid-glass
- https://developer.apple.com/documentation/technologyoverviews/adopting-liquid-glass
- https://developer.apple.com/design/human-interface-guidelines/materials

## Workflow

1. **Decide the layers before styling.** Content layer (backgrounds, cards, lists, text, media) vs functional layer (nav bar, tab bar, toolbar, floating buttons, sheets, menus, popovers). Only the functional layer gets glass.
2. **Give glass something to refract.** Glass over a flat white or flat black page looks like a gray box. The content layer needs real color and detail: imagery, gradients, mesh blobs, illustrations. If the project has none, add a rich backdrop first.
3. **Copy the assets** into the project: `assets/glass-apple.css` (tokens + components) and optionally `assets/glass-apple.js` (pointer light, segmented thumb, tab-bar minimize, slider fill). Keep the `--ga-*` tokens; adjust accent and radii only.
4. **Build with the components** in `references/components.md` (markup patterns). Add `class="ga-root"` on the page wrapper for font, label colors and background.
5. **Run the checklist** below before finishing, and test light, dark, reduced transparency, increased contrast and reduced motion.

## The rules (from Apple's HIG, adapted)

**Where glass goes**
- Glass only on navigation and controls that float above content: top bar, floating tab bar, toolbars, primary floating buttons, sheets, menus, popovers.
- **Never in the content layer.** Cards, list rows, article blocks, hero sections use `.ga-material-*` (blur, no specular rim) or plain surfaces. Exception: the knob of a slider or toggle turns glass while pressed.
- **Use it sparingly.** A screen should have a handful of glass elements. If everything is glass, nothing has hierarchy.
- **Never stack glass on glass** and never nest `.ga-glass` inside `.ga-glass`; the inner one loses its blur. Adjacent controls share one surface via `.ga-group` (the web version of `GlassEffectContainer`).

**Variants**
- *Regular* (default): blurs and adjusts luminosity, keeps text legible. Use for anything with text: bars, sheets, menus, sidebars, popovers.
- *Clear* (`.ga-glass--clear`): highly translucent. Only over photo/video/rich media. If the media is bright, add a dim layer at 35% black (`.ga-dim` on the media wrapper).

**Color**
- Color goes on the glass as a tint (`.ga-glass--tint`) and only for the single primary action. Keep controls and navigation otherwise neutral so content provides the color.
- Use system-style colors or define custom ones with light, dark and increased-contrast variants.
- Text on glass uses vibrant label levels (`--ga-label`, `--ga-label-2`, `--ga-label-3`). Avoid the lowest level on thin materials.

**Shape and layout**
- Capsules for buttons, bars and tab bars; large rounded rects for sheets and sidebars. Radii are **concentric**: inner radius = outer radius − padding.
- Lists, forms and rows get generous height (≥ 52px) and padding; grouped sections use big corner radius. Section headers in **Title Case**, not ALL CAPS.
- Navigation floats and content can extend beneath it. Add a scroll edge fade (`.ga-edge-top` / `.ga-edge-bottom`) so scrolling content stays out from under bar labels.
- Mobile tab bar minimizes while scrolling down and expands scrolling up. Search can be its own trailing item.
- Group related toolbar actions on one surface; separate unrelated groups with a gap. Do not mix text and icons within one group. Every icon-only control needs an `aria-label`.
- Sheets: larger radius, inset from screen edges so content peeks through; a full-height sheet becomes more opaque (`.ga-sheet--full`).

**Motion**
- Spring easing with slight overshoot (`--ga-spring`). Press state scales to ~96% and lights up. Elements morph rather than pop (menu grows from its button, segmented thumb slides).
- Respect `prefers-reduced-motion`.

**Accessibility (non-negotiable)**
- `prefers-reduced-transparency` and `prefers-contrast: more` fall back to solid surfaces with a visible edge (already in the CSS).
- Check text contrast over the *busiest* part of the backdrop, not the average. Body text ≥ 4.5:1. If it fails, switch to a thicker material or regular variant before darkening everything.
- Keyboard focus ring visible on every glass control. Touch targets ≥ 44×44px.
- Performance: limit large `backdrop-filter` areas, avoid animating blur radius, keep blur ≤ ~24px on mobile. Do not apply it to long scrolling lists of rows.

## Pre-delivery checklist

- [ ] Glass only on functional layer; content layer uses materials
- [ ] No glass inside glass; adjacent controls grouped
- [ ] ≤ one tinted (prominent) action per view
- [ ] Backdrop is rich enough that the glass reads as glass
- [ ] Light and dark both checked, text contrast verified
- [ ] Reduced transparency / increased contrast / reduced motion fallbacks work
- [ ] Icons labelled, focus visible, targets ≥ 44px
- [ ] Section headers Title Case, concentric radii, spring motion
- [ ] Apply any footer or credit convention the user has asked for on websites

## Optional: refraction (Chromium only)

True lensing (edge distortion) is possible with an SVG `feDisplacementMap` filter used as `backdrop-filter: url(#lens)`. It only works in Chromium and is fragile. Treat it as progressive enhancement behind `@supports`, never as a requirement; see `references/components.md`.

## Files

- `assets/glass-apple.css` – tokens, glass material, controls, containers, a11y fallbacks
- `assets/glass-apple.js` – optional helpers
- `references/components.md` – markup patterns for every component, plus the refraction snippet
- `references/native.md` – real SwiftUI/UIKit/AppKit Liquid Glass APIs
