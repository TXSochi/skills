---
name: mengto-skills
description: Library of 277 design and build playbooks by Meng To (MengTo/Skills, MIT) for web design, WebGL/Three.js, GSAP scroll, glass UI, 3D, game dev, illustration, video and media. Use when Mike asks for a MengTo skill by name, or wants a web/3D/motion effect one of these covers.
---

# MengTo Skills library

277 skills from github.com/MengTo/Skills (MIT, © Meng To), bundled as one skill. The skills are packed in `library.tar.gz` (a saved skill can hold only 200 files). Inside it, each skill sits in its own folder `skills/<category>/<skill-name>/` with its own `SKILL.md` and, for some, `REFERENCES.md`, `scripts/`, `agents/` or starter code. `INDEX.md` lists them all.

## How to use

1. Find the right skill. Do not read `INDEX.md` whole (it lists all 277). Search it instead, for example `grep -i "glass" <this skill's folder>/INDEX.md`. If Mike names a skill ("refract-rain-glass", "threejs-towers"), find its line with `grep -i "<name>" INDEX.md`.
2. Unpack only that skill into the working directory, using the folder from its INDEX line:
   `tar -xzf <this skill's folder>/library.tar.gz -C . skills/<category>/<skill-name>`
   Without a shell, read its SKILL.md from `https://github.com/MengTo/Skills/blob/main/agent-skills/<category>/<skill-name>/SKILL.md` instead.
3. Read that skill's `SKILL.md` in full, plus `REFERENCES.md` if it has one, before writing code. Use the narrowest skill that fits; combine two only when the task clearly needs both.
4. Follow it as written, adapted to Mike's project: keep the project's own fonts, colours and content.
5. Code copied or adapted from these skills keeps an MIT notice for Meng To in the source (a comment is enough). A visible footer credit is not required. Every site built for Mike still carries the footer credit "© Michael C".

## Categories

| Folder | Skills | Covers |
|---|---|---|
| web-design | 115 | Landing pages, layouts and visual systems, glass, rain, dither, lasers, particles, cursor trails, GSAP and ScrollTrigger, Lenis, Three.js, WebGL, globes, scroll storytelling |
| game-development | 42 | Three.js browser games: worlds, characters, inventory, farming, fishing, combat design, HUDs, audio, testing and shipping |
| 3d | 36 | Three.js lighting, materials, virtual tours, procedural scenes, scroll camera moves |
| codex | 20 | Agent workflows: verify loops, full-page capture, browser video recording, animation and performance audits, turning techniques into skills |
| illustration | 14 | Illustration styles (halftone, ink sketch, flat, isometric, gouache, one-line...) |
| video-editing | 12 | Shorts and tutorial films from projects and landing pages |
| procedural-film | 9 | Procedural short films (hands, chrome wordmarks, AR readouts, lens effects) |
| game-combat | 7 | Combat animation and spell VFX (fire, ice, lightning, water) |
| ui | 7 | Glass controls, segmented menus, avoiding and auditing AI design slop |
| media | 7 | HTML explainer videos and reels, asset images, avatars, URL to motion design |
| workflow | 5 | Ship-a-change loop, progress screenshots, score-to-target, thread manager, demo release |
| mac-development | 3 | Mac apps with Three.js, 3D realism loop, reverse-engineering devices and apps |

## Missing pieces in this bundle

Images, videos and demo folders were left out to keep the bundle small, so a `SKILL.md` may link a preview picture that is not here. Nothing a skill needs to run was removed: text, scripts, shaders, starter code and data files are all included. If a skill needs one of its images, fetch it from `https://github.com/MengTo/Skills/tree/main/agent-skills/<category>/<skill-name>`.

Bundled from the repo as of 8 Dec 2026. To update, re-download the repo and rebuild the bundle.
