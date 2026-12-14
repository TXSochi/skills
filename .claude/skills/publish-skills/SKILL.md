---
name: publish-skills
description: Use when Mike says /publish-skills, "sync skill", "update web skill" or "publish my skills": copies new and changed skills from his Claude account into this repo, fills in the details each page needs, rebuilds the catalogue site and pushes it so Vercel deploys.
---

# Publish skills

This repo is the source of Mike's skills catalogue. `skills/<name>/` holds each skill exactly as it is in his Claude account, `meta/<name>.json` holds what the page shows (summary, author, how to use, previews), and `npm run build` turns both into the site in `dist/`. Vercel builds and deploys on every push to the main branch.

Run every step from the repo root. Reply in the language Mike writes in.

## 1. Get the latest

1. `git pull` so you start from what is live.
2. If `node_modules/` is missing, run `npm install`.

## 2. Copy the skills in

- Run `npm run sync -- --scan-all`. It reads Claude Code's copy of the skills in Mike's Claude account (`~/.claude/skills/synced/`), copies every skill he uploaded himself, skips Anthropic's built-in skills, and writes `sync-report.json`.
- If it says it cannot find that folder, Claude Code is not signed in with his Claude account or is older than 2.1.273. Ask Mike to download the skills he wants from Claude (Customize › Skills › … › Download) and run `npm run sync -- --zip <file.zip> [more.zip]`.
- Mike may also hand you ZIPs or folders directly. Use `--zip` for ZIPs and `--from <folder>` for a folder of skill folders.
- Read `sync-report.json`. Tell Mike in a few lines what is new, what changed, and what is in the repo but no longer in his account. Never delete a skill from the repo unless he asks.

## 3. Check for private details

The report lists local paths, email addresses, API keys, Figma file links and the words in `.private-words` (a git-ignored list of client names and similar). For each finding, show Mike the line and ask him to choose:

- publish as it is,
- keep the skill as a draft (`"status": "draft"`), or
- change the wording in Claude itself (the next sync would overwrite a change made only in this repo).

Never publish an API key or token. If one appears, make the skill a draft and tell Mike to remove the key from the skill in Claude and revoke it.

## 4. Fill in new skills

A new skill gets a draft `meta/<name>.json` with `needsReview`. Read its SKILL.md, then ask Mike in one message (use the question tool if there is one):

- **Category**, one of the `categories` ids in `site.config.json`.
- **Who made it.** His own, adapted from someone else's work, or someone else's skill. For anything not fully his: the author's name and link, the original repo, the license, and the install command from the original if it has one (`npx skills add <repo-url> --skill <name>`). Keep LICENSE files in the skill folder.
- **Preview.** A picture or a short video of what the skill made, if he has one. Otherwise the page shows the first lines of SKILL.md, which is fine.

Write the rest yourself and show it to him before publishing:

- `summary`: one plain sentence on what it does and for whom. No hype words (supercharge, seamless, unlock, magic), no exclamation marks.
- `usage`: one or two sentences on when and how to call it.
- `examples`: one to three prompts he would really type, starting with `/<name>` when it has a slash name.
- `needs`: what it must have to run fully, for example `Code execution (a shell)`, `Playwright`, `ffmpeg`, `Figma connector with edit access`.

When he agrees, set `"status": "published"` and remove `needsReview`.

For a changed skill, compare the new SKILL.md with the page (`git diff skills/<name>`). If what it does changed, update `summary`, `usage` and `examples` and tell Mike.

## 5. Previews

- Put files in `previews/<name>/` and list them in `meta/<name>.json` under `previews` as `{ "src", "alt", "caption" }`. Add `"focus": "left top"` (any CSS object-position) when the thumbnail on the home page should show a different part of the picture.
- Images: JPG or WebP, at most 1600 px wide and under about 1 MB. Video: MP4 under 8 MB with a `"poster"` image.
- Only use pictures the skill really made, or the original author's own preview with credit in the caption. No stock images and no mock-ups of results that never happened.

## 6. Build and check

1. `npm run build`. It lists the skills it left out as drafts.
2. Look at the result: `npm run dev` serves `dist/`, or open `dist/index.html` after `npm run build:preview`. Check the home page and every new or changed skill page at desktop and phone width. Fix anything broken before pushing.

## 7. Publish

1. `git add -A`, then commit with a message like `Sync skills: add warp-carousel, update mockup-preview`.
2. `git push`. Vercel builds and deploys in about a minute.
3. Tell Mike what went live, with the links to the new or changed pages (`<siteUrl>/skills/<name>/`), and which skills are still drafts and why.

## Add or update a project

The home page also lists Mike's projects, from `projects.json`. When Mike asks to add or change a project, or a run of this skill comes after he shipped something new:

1. Add or edit one object in `projects.json` (fields are in the README). Ask Mike for anything you cannot see yourself: the category, the industry, and whether it is live, a prototype or in progress.
2. `url` only for a public live address. `github` only for a public repository. Never list client or employer work, because the site is public.
3. Thumbnail: a 960 × 600 JPG in `project-previews/`, ideally the Behance cover or a desktop frame from /mockup-preview. No picture is fine; the card then shows a name plate.
4. Set `updatedAt` to the date of the last deploy, then build and check the grid as in step 6.

## Rules

- The skill folder in `skills/` is always a straight copy of the account version. Page text lives in `meta/`, never in the skill folder.
- Never publish Anthropic's built-in skills.
- Credit every skill that is not Mike's own, and keep its license file.
- Every page carries the footer credit `© Michael C`; do not remove it.
