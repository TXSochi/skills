# Skills

The catalogue of Claude skills I use for design work, built as a static site. Each skill gets a page with what it does, how to use it, who made it, a preview, a ZIP download and install steps for Claude, Claude Code, Gemini, ChatGPT and Codex.

© Michael C

## How it fits together

```
skills/<name>/          the skill exactly as it is in my Claude account (SKILL.md + its files)
meta/<name>.json        what the page shows: summary, author, how to use, previews, status
previews/<name>/        pictures or videos of what the skill made
site.config.json        site title, URL, repo link and the category list
scripts/sync-from-claude.mjs   copies skills from my Claude account into skills/
scripts/build.mjs       builds dist/: pages, ZIP and .skill downloads, catalog.json, sitemap
src/                    the site's CSS and JS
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

## Licenses

The site code is mine. Each skill keeps its own license: third-party skills are credited on their page and keep their license files (Hallmark and Hairline under MIT, unslop under CC BY 4.0, MengTo/Skills under MIT).
