# Projects & skills

One index of everything I have made with Claude: my projects and the Claude skills I use for design work, built as a static site. The home page is a filterable grid (type, category, industry, status, search). Each skill also gets its own page with what it does, how to use it, who made it, a preview, a ZIP download and install steps for Claude, Claude Code, Gemini, ChatGPT and Codex.

© Michael C

## How it fits together

```
skills/<name>/          the skill exactly as it is in my Claude account (SKILL.md + its files)
meta/<name>.json        what the page shows: summary, author, how to use, previews, status
previews/<name>/        pictures or videos of what the skill made
projects.json           every project on the index (one entry each, see below)
project-previews/       16:10 thumbnails for projects, named in projects.json
site.config.json        site title, URL, repo link and the category list
scripts/sync-from-claude.mjs   copies skills from my Claude account into skills/
scripts/build.mjs       builds dist/: pages, ZIP and .skill downloads, catalog.json, sitemap
src/                    the site's CSS and JS
middleware.js           the password pop-up (reads SITE_PASSWORD from Vercel)
.claude/skills/publish-skills/  the /publish-skills skill for Claude Code
```

Nothing in `dist/` is committed. Vercel runs `npm run build` on every push.

## Update the site

Open Claude Code in this folder and type `/publish-skills`. It pulls, syncs, asks for the details a new skill needs, checks for private details, builds, commits and pushes.

By hand:

```bash
npm install
npm run sync -- --scan-all   # copy new and changed skills from my Claude account
npm run build                # build dist/
npm run dev                  # build and serve dist/ locally
git add -A && git commit -m "Sync skills" && git push
```

`npm run sync` reads `~/.claude/skills/synced/`, the copy of claude.ai skills that Claude Code keeps (Claude Code 2.1.273 or later, signed in with the same Claude account). Without it, download skills from Claude and run `npm run sync -- --zip a.zip b.zip`.

A new skill arrives as a draft. It goes live once its `meta/<name>.json` has `"status": "published"`.

Words that must never reach the public site (client names, for example) go one per line in `.private-words`. The file is git-ignored; the sync flags any skill that contains them.

## Password

`middleware.js` puts a password pop-up in front of every page. The password is only in the Vercel environment variable `SITE_PASSWORD` (Project Settings › Environment Variables, for Production and Preview), never in this repo. Without it the pop-up says the password is not set up and nobody gets in. A correct entry is remembered for 30 days; changing `SITE_PASSWORD` signs everyone out. Vercel reads the variable at deploy time, so redeploy after changing it.

The repository itself is public, so `projects.json` and the skills stay readable on GitHub.

## First deploy

1. Create a GitHub repository and push this folder to it.
2. In Vercel, import the repository. `vercel.json` already sets the build command and output folder, so keep the defaults.
3. Put the live address in `siteUrl` and the repository URL in `repo` in `site.config.json`, then push again. This turns on the canonical links, the sitemap and the "Any agent" install tab (`npx skills add <repo> --skill <name>`).

From then on, every push deploys.

## meta/<name>.json

| Field | What it is |
| --- | --- |
| `status` | `published` or `draft` |
| `category` | one of the ids in `site.config.json` |
| `summary` | one plain sentence for the index and the page |
| `usage`, `examples` | how to call it, and prompts to copy |
| `needs` | what it must have to run fully, such as `Code execution (a shell)` |
| `origin` | `own`, `adapted` or `third-party` |
| `author`, `credits`, `source`, `license` | who made it and where the original lives |
| `installFromSource` | install command from the original repo, for third-party skills |
| `previews` | `{ "src", "alt", "caption", "focus" }`, files in `previews/<name>/` |
| `skillId`, `updatedAt` | filled in by the sync |

## projects.json

One object per project in the `projects` list. Projects have no page of their own; the card links to the live site, or to GitHub when there is no live site.

| Field | What it is |
| --- | --- |
| `id` | short unique slug, such as `teduh` |
| `name`, `summary` | card title and one plain sentence |
| `category` | one of `projectCategories` in `site.config.json` (landing, scroll3d, ecommerce, app, saas, dashboard, portfolio, media) |
| `industry` | one of `industries` in `site.config.json` |
| `status` | `live`, `built` (shown as Prototype) or `wip` (In progress) |
| `url` | the live address, only when it is public |
| `github` | only for a public repository; leave private repos out |
| `source` | `chat`, `code` or `both` (Claude chat, Claude Code, or both) |
| `updatedAt` | ISO date of the last deploy; sorts the grid and shows "New" for 14 days |
| `thumb` | file in `project-previews/`, 960 × 600 JPG. Leave it out and the card shows a plain name plate |

Client and employer work stays out of this file, because the site is public.

## Licenses

The site code is mine. Each skill keeps its own license: third-party skills are credited on their page and keep their license files (Hallmark and Hairline under MIT, unslop under CC BY 4.0, MengTo/Skills under MIT).
