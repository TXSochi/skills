// Builds the static site into dist/ from skills/, meta/, previews/ and site.config.json.
// Usage: node scripts/build.mjs            (pretty URLs, for Vercel)
//        node scripts/build.mjs --links=file  (links end in index.html, for opening from disk or a preview host)
//        node scripts/build.mjs --no-downloads (skip ZIP and .skill files)
import fs from 'node:fs';
import path from 'node:path';
import { zipSync } from 'fflate';
import { Marked } from 'marked';
import { ROOT, PREVIEWS_DIR, readJSON, loadSkills } from './lib/skills.mjs';

const args = new Set(process.argv.slice(2));
const FILE_LINKS = args.has('--links=file') || args.has('--preview');
const PREVIEW = args.has('--preview'); // hosted preview: no downloads, no raw files, no full SKILL.md
const DOWNLOADS = !args.has('--no-downloads') && !PREVIEW;
const DIST = path.join(ROOT, 'dist');
const cfg = readJSON(path.join(ROOT, 'site.config.json'), {});
const cats = cfg.categories || [];
const catLabel = id => (cats.find(c => c.id === id) || { label: id }).label;

// ---------- helpers ----------
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const kb = n => n < 1024 ? `${n} B` : n < 1048576 ? `${Math.round(n / 1024)} KB` : `${(n / 1048576).toFixed(1)} MB`;
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const day = iso => { if (!iso) return ''; const d = new Date(iso); return isNaN(d) ? '' : `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`; };
const wbr = s => esc(s).replace(/-/g, '-<wbr>');
const write = (rel, content) => { const f = path.join(DIST, rel); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, content); };
const link = (rel) => FILE_LINKS ? (rel === '' || rel.endsWith('/') ? rel + 'index.html' : rel) : (rel === '' ? './' : rel);
const repo = (cfg.repo || '').replace(/\/$/, '');
const TEXT_EXT = new Set(['.md', '.txt', '.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx', '.py', '.sh', '.css', '.json', '.yaml', '.yml', '.html', '.svg', '.toml']);
const NO_SQUASH = new Set(['.jpg', '.jpeg', '.png', '.webp', '.gif', '.mp4', '.gz', '.zip', '.woff2', '.woff']);

const md = new Marked({ gfm: true });
md.use({
  renderer: {
    html(token) { return esc(token.text ?? token.raw ?? ''); }, // never pass raw HTML from a SKILL.md through
  },
  walkTokens(token) {
    if ((token.type === 'link' || token.type === 'image') && token.href && !/^([a-z]+:|#|\/)/i.test(token.href)) {
      token.href = 'files/' + token.href.replace(/^\.\//, '');
    }
  },
});

// ---------- data ----------
const all = loadSkills();
const skills = all.filter(s => s.meta.status === 'published' && s.raw);
const order = id => { const i = cats.findIndex(c => c.id === id); return i < 0 ? 99 : i; };
skills.sort((a, b) => order(a.meta.category) - order(b.meta.category) || a.name.localeCompare(b.name));
const newest = skills.reduce((m, s) => (s.meta.updatedAt || '') > m ? s.meta.updatedAt : m, '');
const summaryOf = s => s.meta.summary || s.front.description || '';
const authorOf = s => s.meta.author || { name: cfg.owner, url: cfg.ownerUrl };
const runsScripts = s => (s.meta.needs || []).some(n => /code execution|shell/i.test(n));

// ---------- shell ----------
const FONTS = `
@font-face{font-family:"Archivo";src:url("{A}assets/fonts/archivo.woff2") format("woff2");font-weight:100 900;font-stretch:62% 125%;font-display:swap}
@font-face{font-family:"Plex Mono";src:url("{A}assets/fonts/plex-mono-400.woff2") format("woff2");font-weight:400;font-display:swap}
@font-face{font-family:"Plex Mono";src:url("{A}assets/fonts/plex-mono-500.woff2") format("woff2");font-weight:500;font-display:swap}`;

function page({ title, desc, depth, body, canonical }) {
  const A = '../'.repeat(depth);
  const home = link(depth ? A : '');
  const full = cfg.siteUrl ? cfg.siteUrl.replace(/\/$/, '') + '/' + (canonical || '') : '';
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<meta name="claude:search" content="A catalogue of the Claude skills ${esc(cfg.owner)} uses for design work. Each entry explains what the skill does, how to use it, who wrote it and how to install it in Claude, Gemini, ChatGPT or Codex, with a preview and a ZIP download. It reads like a printed index: white paper, black type, one red slash.">
<meta name="description" content="${esc(desc)}">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(desc)}">
${full ? `<link rel="canonical" href="${esc(full)}"><meta property="og:url" content="${esc(full)}">` : ''}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%23111'/%3E%3Cpath d='M19.5 6 12.5 26' stroke='%23e4002b' stroke-width='3.2' stroke-linecap='round'/%3E%3C/svg%3E">
<style>${FONTS.replaceAll('{A}', A)}</style>
<link rel="stylesheet" href="${A}assets/site.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="${home}"><span>${esc(cfg.owner)}</span><span class="brand-sub"><i class="sl">/</i>${esc(cfg.title || 'skills').toLowerCase()}</span></a>
    <nav class="nav" aria-label="Main">
      <a href="${home}#index">Index</a>
      <a href="${home}#install">Install</a>
      ${repo ? `<a href="${esc(repo)}">GitHub</a>` : ''}
    </nav>
  </div>
</header>
<main id="main">
${body}
</main>
<footer class="foot">
  <div class="wrap foot-in">
    <p>© ${new Date().getFullYear()} <a href="${esc(cfg.ownerUrl)}">${esc(cfg.owner)}</a></p>
    <p class="foot-meta">Third-party skills keep their own licenses and credits, listed on each page. <a href="${A}catalog.json">catalog.json</a>${repo ? ` · <a href="${esc(repo)}">Source</a>` : ''}</p>
  </div>
</footer>
<script src="${A}assets/site.js" defer></script>
</body>
</html>`;
}

const slashName = (name, tag = 'span', cls = 'cmd') => `<${tag} class="${cls}"><i class="sl">/</i>${wbr(name)}</${tag}>`;

// ---------- index: projects and skills in one grid ----------
const projects = (readJSON(path.join(ROOT, 'projects.json'), { projects: [] }).projects || []).filter(p => p.id && p.name);
const pCats = cfg.projectCategories || [];
const inds = cfg.industries || [];
const stats = cfg.statuses || [];
const label = (list, id) => (list.find(x => x.id === id) || { label: id || '' }).label;
const SOURCE = cfg.sources || {};
const NOW = Date.now();
const isNew = iso => iso && NOW - new Date(iso).getTime() < 14 * 864e5;

function items() {
  const sk = skills.map(s => ({
    type: 'skill', id: s.name, name: s.name, summary: summaryOf(s), cat: `skill-${s.meta.category}`, catLabel: catLabel(s.meta.category),
    industry: cfg.skillIndustry || 'design', status: 'live', updatedAt: s.meta.updatedAt || null,
    href: link(`skills/${s.name}/`), by: authorOf(s).name,
    thumb: s.meta.previews?.[0] && !/\.(mp4|webm)$/i.test(s.meta.previews[0].src) ? { src: `previews/${s.name}/${s.meta.previews[0].src}`, alt: s.meta.previews[0].alt || '', focus: s.meta.previews[0].focus } : null,
  }));
  const pr = projects.map(p => ({
    type: 'project', id: p.id, name: p.name, summary: p.summary || '', cat: p.category, catLabel: label(pCats, p.category),
    industry: p.industry || '', status: p.status || 'built', updatedAt: p.updatedAt || null,
    href: p.url || p.github || null, url: p.url || null, github: p.github || null, source: p.source || null,
    thumb: p.thumb ? { src: `project-previews/${p.thumb}`, alt: `${p.name}, first screen` } : null,
  }));
  return [...pr, ...sk].sort((a, b) => (b.updatedAt || '').localeCompare(a.updatedAt || ''));
}

function tile(it) {
  const ext = it.type === 'project' && it.href ? ' target="_blank" rel="noopener"' : '';
  const media = it.thumb
    ? `<img src="${esc(it.thumb.src)}" alt="${esc(it.thumb.alt)}" loading="lazy" width="960" height="600"${it.thumb.focus ? ` style="object-position:${esc(it.thumb.focus)}"` : ''}>`
    : it.type === 'skill'
      ? `<span class="ph ph-skill"><span class="ph-name"><i class="sl">/</i>${wbr(it.name)}</span><span class="ph-sub">${esc(it.summary)}</span></span>`
      : `<span class="ph"><span class="ph-name">${esc(it.name)}</span><span class="ph-sub">${esc(it.catLabel)}</span></span>`;
  const thumb = it.href
    ? `<a class="tile-img" href="${esc(it.href)}"${ext} tabindex="-1" aria-hidden="true">${media}</a>`
    : `<span class="tile-img">${media}</span>`;
  const name = it.type === 'skill' ? `<i class="sl">/</i>${wbr(it.name)}` : esc(it.name);
  const title = it.href ? `<a href="${esc(it.href)}"${ext}>${name}</a>` : name;
  const badge = it.type === 'skill' ? '<span class="badge badge-skill">Skill</span>'
    : `<span class="badge badge-${esc(it.status)}">${esc(label(stats, it.status))}</span>`;
  const meta = it.type === 'skill'
    ? [`<span>${esc(it.by)}</span>`]
    : [it.source ? `<span>${esc(SOURCE[it.source] || it.source)}</span>` : '',
       it.url ? `<a href="${esc(it.url)}" target="_blank" rel="noopener">Live site</a>` : '',
       it.github ? `<a href="${esc(it.github)}" target="_blank" rel="noopener">GitHub</a>` : ''].filter(Boolean);
  const text = [it.name, it.summary, it.catLabel, label(inds, it.industry), it.by || '', it.type].join(' ').toLowerCase();
  return `<li class="tile" data-type="${it.type}" data-cat="${esc(it.cat)}" data-ind="${esc(it.industry)}" data-status="${esc(it.status)}" data-text="${esc(text)}">
    ${thumb}
    ${isNew(it.updatedAt) ? '<span class="new">New</span>' : ''}
    <div class="tile-cap">
      <h3 class="tile-name${it.type === 'skill' ? ' mono' : ''}">${title}</h3>
      ${badge}
      <span class="tile-kind">${esc(it.catLabel)}</span>
    </div>
    <p class="tile-sum">${esc(it.summary)}</p>
    ${meta.length ? `<p class="tile-meta">${meta.join('<span aria-hidden="true">·</span>')}</p>` : ''}
  </li>`;
}

function indexPage() {
  const all = items();
  const nP = all.filter(i => i.type === 'project').length, nS = all.length - nP;
  const used = (key, val) => all.some(i => i[key] === val);
  const btn = (f, v, text, pressed = false, extra = '') => `<button type="button" class="${f === 'type' || f === 'status' ? 'seg-btn' : 'chip'}" data-f="${f}" data-v="${esc(v)}" aria-pressed="${pressed}"${extra}>${text}</button>`;
  const typeSeg = [btn('type', 'all', `All <span data-count>${all.length}</span>`, true), btn('type', 'project', `Projects <span data-count>${nP}</span>`), btn('type', 'skill', `Skills <span data-count>${nS}</span>`)].join('');
  const statusSeg = [btn('status', 'all', 'All', true), ...stats.filter(s => used('status', s.id)).map(s => btn('status', s.id, esc(s.label)))].join('');
  const catChips = [
    ...pCats.filter(c => used('cat', c.id)).map(c => btn('cat', c.id, `${esc(c.label)} <span data-count></span>`, false, ' data-for="project"')),
    ...cats.filter(c => used('cat', `skill-${c.id}`)).map(c => btn('cat', `skill-${c.id}`, `<i class="sl">/</i>${esc(c.label)} <span data-count></span>`, false, ' data-for="skill"')),
  ].join('');
  const indChips = inds.filter(c => used('industry', c.id)).map(c => btn('ind', c.id, `${esc(c.label)} <span data-count></span>`)).join('');

  const body = `
<section class="wrap hero">
  <h1>${esc(cfg.headline)}</h1>
  <div class="hero-side">
    <p class="lede">${esc(cfg.intro)}</p>
    <div class="actions">
      <a class="btn btn-ink" href="#index">Browse ${nP} projects and ${nS} skills</a>
      <a class="btn" href="#install">How to install a skill</a>
    </div>
    <p class="meta-line">Skills last synced from my Claude account ${esc(day(newest))}</p>
  </div>
</section>

<section class="wrap sect" id="index" aria-labelledby="index-h">
  <h2 id="index-h" class="vh">Index</h2>
  <div class="filters">
    <div class="filter-top">
      <div class="seg" role="group" aria-label="Type">${typeSeg}</div>
      <div class="filter-right">
        <label class="search"><span class="vh">Search projects and skills</span>${ICON.search}<input id="q" type="search" placeholder="Search" autocomplete="off"><kbd>/</kbd></label>
        <div class="seg seg-sm" role="group" aria-label="Status"><span class="seg-label">Status</span>${statusSeg}</div>
      </div>
    </div>
    <div class="chip-rows">
      <div class="chip-row" role="group" aria-label="Category"><span class="row-label">Category</span><div class="chips">${catChips}</div></div>
      <div class="chip-row" role="group" aria-label="Industry"><span class="row-label">Industry</span><div class="chips">${indChips}</div></div>
    </div>
  </div>
  <p class="result-line" aria-live="polite"><span id="shown">${all.length}</span> shown <button type="button" class="reset" hidden>Clear filters</button></p>
  <ul class="grid">${all.map(tile).join('')}</ul>
  <p class="empty" hidden>Nothing matches these filters. Try clearing one.</p>
</section>

<section class="wrap sect" id="install" aria-labelledby="install-h">
  <div class="sect-head"><h2 id="install-h">Install a skill</h2><p class="sect-sub">One folder works in every agent that reads SKILL.md. Each skill page has the exact commands.</p></div>
  ${installTable(null)}
</section>`;
  return page({ title: `${cfg.owner} · Projects & skills`, desc: cfg.intro, depth: 0, body, canonical: '' });
}

// ---------- install ----------
function installSteps(s) {
  const n = s ? s.name : '<name>';
  const zip = s ? `${n}.zip` : '<name>.zip';
  const skill = s ? `${n}.skill` : '<name>.skill';
  const rows = [
    { id: 'claude', label: 'Claude', note: 'claude.ai and the desktop app', steps: [s ? `Download <code>${esc(zip)}</code>.` : 'Download the ZIP from the skill’s page.', 'Open Customize › Skills (Plugins in newer builds), choose Upload, and pick the ZIP.', 'Turn the skill on. Call it with its slash name or just describe the task.'] },
    { id: 'claude-code', label: 'Claude Code', steps: ['Unzip into your skills folder:'], cmd: `unzip ${zip} -d ~/.claude/skills/` },
    { id: 'gemini-cli', label: 'Gemini CLI', steps: [s ? `Download <code>${esc(skill)}</code> and install it:` : 'Download the .skill file from the skill’s page and install it:'], cmd: `gemini skills install ./${skill}`, alt: repo ? `gemini skills install ${repo}.git --path skills/${n}` : null },
    { id: 'gemini-app', label: 'Gemini app', steps: ['On gemini.google.com open Skills and upload the skill folder from the ZIP, or create the skill and paste SKILL.md.'] },
    { id: 'chatgpt', label: 'ChatGPT', steps: ['Plugins › Skills › Add › Upload from your computer, then pick the ZIP. Needs a plan that includes Skills.'] },
    { id: 'codex', label: 'Codex', steps: ['Unzip into the Codex skills folder:'], cmd: `unzip ${zip} -d ~/.codex/skills/` },
  ];
  if (repo) rows.push({ id: 'npx', label: 'Any agent', steps: ['The skills CLI copies it into the agents it finds on your machine:'], cmd: `npx skills add ${repo} --skill ${n}` });
  return rows;
}

function cmdBox(cmd) {
  return `<div class="cmdbox"><code>${esc(cmd)}</code><button type="button" class="copy" data-copy="${esc(cmd)}">Copy</button></div>`;
}

function installTable(s) {
  const rows = installSteps(s);
  return `<div class="install" data-tabs>
    <div class="tabs" role="tablist" aria-label="Agent">
      ${rows.map((r, i) => `<button type="button" role="tab" id="tab-${r.id}" aria-controls="panel-${r.id}" aria-selected="${i === 0}" tabindex="${i === 0 ? 0 : -1}">${esc(r.label)}</button>`).join('')}
    </div>
    ${rows.map((r, i) => `<div class="panel" role="tabpanel" id="panel-${r.id}" aria-labelledby="tab-${r.id}" ${i ? 'hidden' : ''}>
      ${r.note ? `<p class="panel-note">${esc(r.note)}</p>` : ''}
      <ol>${r.steps.map(t => `<li>${t}</li>`).join('')}</ol>
      ${r.cmd ? cmdBox(r.cmd) : ''}
      ${r.alt ? `<p class="panel-note">Or straight from the repo:</p>${cmdBox(r.alt)}` : ''}
    </div>`).join('')}
  </div>`;
}

// ---------- skill page ----------
function docPlate(s) {
  const lines = s.raw.split(/\r?\n/).slice(0, 36).join('\n');
  return `<figure class="doc">
    <figcaption><span>SKILL.md</span><span>${kb(Buffer.byteLength(s.raw))}</span></figcaption>
    <pre>${esc(lines)}</pre>
    ${PREVIEW ? '' : '<a class="doc-more" href="#skillmd">Read the whole file</a>'}
  </figure>`;
}

// width and height of a JPEG or PNG, so the gallery can lay pictures out in even rows
function imageSize(file) {
  try {
    const b = fs.readFileSync(file);
    if (b[0] === 0x89 && b[1] === 0x50) return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
    if (b[0] === 0xff && b[1] === 0xd8) {
      let i = 2;
      while (i < b.length) {
        if (b[i] !== 0xff) { i++; continue; }
        const mk = b[i + 1], len = b.readUInt16BE(i + 2);
        if (mk >= 0xc0 && mk <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(mk)) return { w: b.readUInt16BE(i + 7), h: b.readUInt16BE(i + 5) };
        i += 2 + len;
      }
    }
  } catch {}
  return { w: 1600, h: 1000 };
}

function previewBlock(s) {
  const pv = s.meta.previews || [];
  if (!pv.length) return docPlate(s);
  return `<div class="gallery">${pv.map(p => {
    const { w, h } = imageSize(path.join(PREVIEWS_DIR, s.name, p.poster || p.src));
    const r = +(w / h).toFixed(3);
    const src = `../../previews/${esc(s.name)}/${esc(p.src)}`;
    const media = /\.(mp4|webm)$/i.test(p.src)
      ? `<video src="${src}" ${p.poster ? `poster="../../previews/${esc(s.name)}/${esc(p.poster)}"` : ''} muted loop playsinline controls preload="metadata"></video>`
      : `<img src="${src}" alt="${esc(p.alt || '')}" width="${w}" height="${h}" loading="lazy">`;
    return `<figure style="flex:${r} 1 calc(${r} * 340px);max-width:${w}px">${media}${p.caption ? `<figcaption>${esc(p.caption)}</figcaption>` : ''}</figure>`;
  }).join('')}</div>`;
}

function fileList(s) {
  const max = 40;
  const shown = s.files.slice(0, max);
  return `<ul class="files">${shown.map(f => {
    const ext = path.extname(f.rel).toLowerCase();
    const viewable = !PREVIEW && TEXT_EXT.has(ext) && f.size < 300000;
    const label = esc(f.rel);
    return `<li>${viewable ? `<a href="files/${f.rel.split('/').map(encodeURIComponent).join('/')}">${label}</a>` : `<span>${label}</span>`}<span>${kb(f.size)}</span></li>`;
  }).join('')}${s.files.length > max ? `<li class="more"><span>and ${s.files.length - max} more files</span><span></span></li>` : ''}</ul>`;
}

function skillPage(s, i) {
  const a = authorOf(s);
  const prev = skills[i - 1], next = skills[i + 1];
  const third = s.meta.origin === 'third-party';
  const dl = DOWNLOADS ? `../../downloads/${s.name}.zip` : null;
  const card = [
    ['Author', a.url ? `<a href="${esc(a.url)}">${esc(a.name)}</a>` : esc(a.name)],
    ...(s.meta.credits || []).map(c => [esc(c.role ? c.role[0].toUpperCase() + c.role.slice(1) : 'Credit'), c.url ? `<a href="${esc(c.url)}">${esc(c.name)}</a>` : esc(c.name)]),
    s.meta.source ? ['Original', `<a href="${esc(s.meta.source.url)}">${esc(s.meta.source.label)}</a>`] : null,
    s.meta.license ? ['License', esc(s.meta.license)] : null,
    ['Category', esc(catLabel(s.meta.category))],
    ['Updated', esc(day(s.meta.updatedAt))],
    ['Files', `${s.files.length} · ${kb(s.size)}`],
    s.meta.needs?.length ? ['Needs', s.meta.needs.map(esc).join('<br>')] : null,
  ].filter(Boolean);

  const examples = (s.meta.examples || []).map(e => `<li>${cmdBox(e)}</li>`).join('');
  const body = `
<section class="wrap skill-head">
  <p class="crumbs"><a href="${link('../../')}#index">Index</a><span>/</span><span>${esc(catLabel(s.meta.category))}</span></p>
  <div class="skill-grid">
    <div>
      <h1 class="skill-title">${slashName(s.name, 'span', 'cmd cmd-xl')}</h1>
      <p class="lede">${esc(summaryOf(s))}</p>
      <div class="actions">
        ${third && s.meta.source && /github\.com/i.test(s.meta.source.url) ? `<a class="btn btn-ink" href="${esc(s.meta.source.url)}">Get it from ${esc(s.meta.source.label)}</a>${dl ? `<a class="btn" href="${dl}" download>Download this copy</a>` : ''}`
          : (dl ? `<a class="btn btn-ink" href="${dl}" download>Download ZIP</a>` : '')}
        <button type="button" class="btn copy" data-copy="/${esc(s.name)}">Copy /${esc(s.name)}</button>
      </div>
      ${runsScripts(s) ? `<p class="note">${ICON.info}This skill runs scripts. It works fully in agents with a shell (Claude, Claude Code, Gemini CLI, Codex). In chat-only apps it loads as instructions only.</p>` : ''}
    </div>
    <dl class="card">${card.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>
  </div>
</section>

<section class="wrap preview" aria-label="Preview">${previewBlock(s)}</section>

<section class="wrap sect" aria-labelledby="use-h">
  <div class="sect-head"><h2 id="use-h">How to use</h2></div>
  <div class="sect-body">
    <p class="prose">${esc(s.meta.usage || 'Type its slash name in a chat, or describe the task and let Claude pick it.')}</p>
    ${examples ? `<p class="label">Try</p><ul class="examples">${examples}</ul>` : ''}
    ${s.meta.installFromSource ? `<p class="label">Install from the original</p>${cmdBox(s.meta.installFromSource)}` : ''}
  </div>
</section>

<section class="wrap sect" aria-labelledby="inst-h">
  <div class="sect-head"><h2 id="inst-h">Install</h2></div>
  <div class="sect-body">${installTable(s)}</div>
</section>

<section class="wrap sect" aria-labelledby="files-h">
  <div class="sect-head"><h2 id="files-h">Files</h2></div>
  <div class="sect-body">${fileList(s)}</div>
</section>

<section class="wrap sect" id="skillmd" aria-labelledby="md-h">
  <div class="sect-head"><h2 id="md-h">SKILL.md</h2></div>
  <div class="sect-body">
    ${PREVIEW ? `<p class="prose">The full file is on the live site and in the ZIP.</p>` : `<details class="mdbox">
      <summary>Show the full file <span>${kb(Buffer.byteLength(s.raw))}</span></summary>
      <article class="md">${md.parse(s.body)}</article>
    </details>
    <p class="raw"><a href="SKILL.md">Open raw SKILL.md</a></p>`}
  </div>
</section>

<nav class="wrap pager" aria-label="More skills">
  ${prev ? `<a href="${link(`../${prev.name}/`)}"><span>Previous</span>${slashName(prev.name)}</a>` : '<span></span>'}
  ${next ? `<a class="next" href="${link(`../${next.name}/`)}"><span>Next</span>${slashName(next.name)}</a>` : '<span></span>'}
</nav>`;
  return page({ title: `/${s.name} · ${cfg.owner} skills`, desc: summaryOf(s), depth: 2, body, canonical: `skills/${s.name}/` });
}

// ---------- icons (lucide, 1.5 stroke) ----------
const svg = d => `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const ICON = {
  left: svg('<path d="m15 18-6-6 6-6"/>'),
  right: svg('<path d="m9 18 6-6-6-6"/>'),
  search: svg('<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>'),
  info: svg('<circle cx="12" cy="12" r="9"/><path d="M12 16v-4M12 8h.01"/>'),
};

// ---------- write ----------
fs.rmSync(DIST, { recursive: true, force: true });
fs.mkdirSync(DIST, { recursive: true });
const nm = path.join(ROOT, 'node_modules');
const fontSrc = [
  ['@fontsource-variable/archivo/files/archivo-latin-wdth-normal.woff2', 'archivo.woff2'],
  ['@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2', 'plex-mono-400.woff2'],
  ['@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2', 'plex-mono-500.woff2'],
];
for (const [from, to] of fontSrc) { const f = path.join(nm, from); if (fs.existsSync(f)) { fs.mkdirSync(path.join(DIST, 'assets/fonts'), { recursive: true }); fs.copyFileSync(f, path.join(DIST, 'assets/fonts', to)); } }
for (const f of ['site.css', 'site.js']) fs.copyFileSync(path.join(ROOT, 'src', f), path.join(DIST, 'assets', f));

write('index.html', indexPage());
for (const p of projects) if (p.thumb) {
  const from = path.join(ROOT, 'project-previews', p.thumb);
  if (fs.existsSync(from)) write(`project-previews/${p.thumb}`, fs.readFileSync(from)); else console.warn(`! missing project preview ${p.thumb}`);
}
skills.forEach((s, i) => {
  write(`skills/${s.name}/index.html`, skillPage(s, i));
  if (!PREVIEW) write(`skills/${s.name}/SKILL.md`, s.raw);
  if (!PREVIEW) for (const f of s.files) {
    const ext = path.extname(f.rel).toLowerCase();
    if (TEXT_EXT.has(ext) && f.size < 300000) write(`skills/${s.name}/files/${f.rel}`, fs.readFileSync(f.full));
  }
  const pdir = path.join(PREVIEWS_DIR, s.name);
  for (const p of s.meta.previews || []) for (const k of [p.src, p.poster].filter(Boolean)) {
    const from = path.join(pdir, k);
    if (fs.existsSync(from)) write(`previews/${s.name}/${k}`, fs.readFileSync(from)); else console.warn(`! missing preview ${s.name}/${k}`);
  }
  if (DOWNLOADS) {
    const entries = {};
    for (const f of s.files) entries[`${s.name}/${f.rel}`] = [fs.readFileSync(f.full), { level: NO_SQUASH.has(path.extname(f.rel).toLowerCase()) ? 0 : 6 }];
    const zip = zipSync(entries);
    write(`downloads/${s.name}.zip`, zip);
    write(`downloads/${s.name}.skill`, zip);
  }
});

const base = cfg.siteUrl ? cfg.siteUrl.replace(/\/$/, '') + '/' : '';
write('catalog.json', JSON.stringify({
  owner: cfg.owner, updated: newest, count: skills.length,
  skills: skills.map(s => ({
    name: s.name, summary: summaryOf(s), category: s.meta.category, author: authorOf(s), license: s.meta.license || null,
    source: s.meta.source || null, updatedAt: s.meta.updatedAt || null, needs: s.meta.needs || [],
    page: `${base}skills/${s.name}/`, skillMd: `${base}skills/${s.name}/SKILL.md`, zip: DOWNLOADS ? `${base}downloads/${s.name}.zip` : null,
  })),
  projects: projects.map(p => ({ ...p, thumb: p.thumb ? `${base}project-previews/${p.thumb}` : null })),
}, null, 2));
if (cfg.siteUrl) {
  write('sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n<url><loc>${esc(base)}</loc></url>\n${skills.map(s => `<url><loc>${esc(base)}skills/${s.name}/</loc></url>`).join('\n')}\n</urlset>\n`);
  write('robots.txt', `User-agent: *\nAllow: /\nSitemap: ${base}sitemap.xml\n`);
}
const drafts = all.filter(s => s.meta.status !== 'published').map(s => s.name);
console.log(`Built ${skills.length} skill pages and an index of ${projects.length} projects into dist/${drafts.length ? ` (drafts not published: ${drafts.join(', ')})` : ''}`);
