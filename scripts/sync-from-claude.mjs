// Copies skills from your Claude account into skills/, and writes a report of what changed.
//
//   npm run sync                       reads Claude Code's copy of your claude.ai skills
//   npm run sync -- --from <folder>    reads another folder (one skill per subfolder)
//   npm run sync -- --zip a.zip b.zip  imports skill ZIPs downloaded from Claude (Customize › Skills › … › Download)
//   npm run sync -- --dry              shows what would change, writes nothing
//   npm run sync -- --scan-all         also checks unchanged skills for private details
//
// Words you never want on the public site (client names, for example) go one per line in
// .private-words at the repo root. That file is git-ignored, so the list itself stays private.
//
// Claude Code keeps a copy of the skills in your Claude account under ~/.claude/skills/synced/<id>/
// (Claude Code 2.1.273 or later, signed in with the same account). Only skills you uploaded
// yourself (isOwn) are copied; Anthropic's built-in skills are skipped.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import crypto from 'node:crypto';
import { unzipSync } from 'fflate';
import { ROOT, SKILLS_DIR, META_DIR, readJSON, listFiles, parseSkillMd } from './lib/skills.mjs';

const argv = process.argv.slice(2);
const DRY = argv.includes('--dry');
const SCAN_ALL = argv.includes('--scan-all');
const opt = (k) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : null; };
const zips = argv.includes('--zip') ? argv.slice(argv.indexOf('--zip') + 1).filter(a => !a.startsWith('--')) : [];
const cfg = readJSON(path.join(ROOT, 'site.config.json'), {});
const ignore = new Set(cfg.syncIgnore || []);
const privateWords = (() => { try { return fs.readFileSync(path.join(ROOT, '.private-words'), 'utf8').split(/\r?\n/).map(w => w.trim()).filter(Boolean); } catch { return []; } })();
const report = { at: new Date().toISOString(), source: null, added: [], updated: [], unchanged: [], missing: [], notInAccount: [], privacy: [], errors: [] };

const hashDir = (dir) => {
  if (!fs.existsSync(dir)) return null;
  const h = crypto.createHash('sha1');
  for (const f of listFiles(dir)) { h.update(f.rel); h.update(fs.readFileSync(f.full)); }
  return h.digest('hex');
};
const copyDir = (from, to) => { fs.rmSync(to, { recursive: true, force: true }); fs.cpSync(from, to, { recursive: true }); };

// things that should not end up on a public page
const PRIVATE = [
  [/[A-Za-z]:\\(?:Users|Documents|Claude Project|Projects)\\[^\s"'`)]{2,}/g, 'a local Windows path'],
  [/\/Users\/[A-Za-z0-9._-]+\/[^\s"'`)]+/g, 'a local macOS path'],
  [/[A-Za-z0-9._%+-]+@(?!example\.(?:com|org))[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g, 'an email address'],
  [/\b(?:sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|xox[bp]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,})\b/g, 'something that looks like an API key'],
  [/figma\.com\/(?:design|file)\/[A-Za-z0-9]{10,}/g, 'a link to a Figma file'],
];
const TEXT = /\.(md|txt|js|mjs|cjs|ts|tsx|jsx|py|sh|json|ya?ml|html|css|toml)$/i;
function scan(name, dir) {
  for (const f of listFiles(dir)) {
    if (!TEXT.test(f.rel) || f.size > 400000) continue;
    const lines = fs.readFileSync(f.full, 'utf8').split(/\r?\n/);
    lines.forEach((line, i) => {
      for (const [re, what] of PRIVATE) for (const m of line.matchAll(re)) report.privacy.push({ skill: name, file: f.rel, line: i + 1, what, text: m[0].slice(0, 80) });
    });
    for (const word of privateWords) {
      const re = new RegExp(`\\b${word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`, 'i');
      lines.forEach((line, i) => { if (re.test(line)) report.privacy.push({ skill: name, file: f.rel, line: i + 1, what: `the word "${word}"`, text: line.trim().slice(0, 80) }); });
    }
  }
}

function ensureMeta(name, info) {
  const file = path.join(META_DIR, `${name}.json`);
  const meta = readJSON(file);
  if (meta) {
    let changed = false;
    for (const k of ['skillId', 'updatedAt']) if (info[k] && meta[k] !== info[k]) { meta[k] = info[k]; changed = true; }
    if (changed && !DRY) fs.writeFileSync(file, JSON.stringify(meta, null, 2) + '\n');
    return;
  }
  const hasScripts = fs.existsSync(path.join(SKILLS_DIR, name, 'scripts'));
  const stub = {
    name, status: 'draft', category: '', summary: info.description || '', origin: 'own',
    author: { name: cfg.owner, url: cfg.ownerUrl }, credits: [], source: null, license: null, installFromSource: null,
    usage: '', examples: [], needs: hasScripts ? ['Code execution (a shell)'] : [], previews: [],
    skillId: info.skillId || null, updatedAt: info.updatedAt || new Date().toISOString(),
    needsReview: ['category', 'summary', 'usage', 'examples', 'author', 'previews'],
  };
  if (!DRY) { fs.mkdirSync(META_DIR, { recursive: true }); fs.writeFileSync(file, JSON.stringify(stub, null, 2) + '\n'); }
}

function take(name, fromDir, info) {
  if (ignore.has(name)) return;
  if (!/^[a-z0-9][a-z0-9-]{0,63}$/.test(name)) { report.errors.push(`${name}: not a valid skill name`); return; }
  if (!fs.existsSync(path.join(fromDir, 'SKILL.md'))) { report.missing.push(name); return; }
  const to = path.join(SKILLS_DIR, name);
  const before = hashDir(to), after = hashDir(fromDir);
  if (before === after) { report.unchanged.push(name); ensureMeta(name, info); if (SCAN_ALL) scan(name, fromDir); return; }
  if (!DRY) copyDir(fromDir, to);
  (before ? report.updated : report.added).push(name);
  ensureMeta(name, info);
  scan(name, fromDir);
}

function findSynced() {
  const given = opt('--from');
  if (given) return path.resolve(given);
  const base = path.join(os.homedir(), '.claude', 'skills', 'synced');
  if (!fs.existsSync(base)) return null;
  const dirs = fs.readdirSync(base, { withFileTypes: true }).filter(d => d.isDirectory()).map(d => path.join(base, d.name))
    .filter(d => fs.existsSync(path.join(d, 'manifest.json')))
    .sort((a, b) => fs.statSync(path.join(b, 'manifest.json')).mtimeMs - fs.statSync(path.join(a, 'manifest.json')).mtimeMs);
  return dirs[0] || null;
}

fs.mkdirSync(SKILLS_DIR, { recursive: true });

if (zips.length) {
  report.source = 'zip';
  for (const z of zips) {
    try {
      const files = unzipSync(fs.readFileSync(z));
      const names = Object.keys(files).filter(n => !n.endsWith('/') && !n.startsWith('__MACOSX'));
      const md = names.find(n => /(^|\/)SKILL\.md$/.test(n) && n.split('/').length <= 2);
      if (!md) { report.errors.push(`${z}: no SKILL.md at the top of the ZIP`); continue; }
      const prefix = md.includes('/') ? md.slice(0, md.lastIndexOf('/') + 1) : '';
      const front = parseSkillMd(new TextDecoder().decode(files[md])).data;
      const name = String(front.name || prefix.replace(/\/$/, '') || path.basename(z, path.extname(z))).trim();
      const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'skill-'));
      for (const n of names.filter(n => n.startsWith(prefix))) {
        const rel = n.slice(prefix.length); if (!rel || rel.includes('..')) continue;
        fs.mkdirSync(path.join(tmp, path.dirname(rel)), { recursive: true });
        fs.writeFileSync(path.join(tmp, rel), files[n]);
      }
      take(name, tmp, { description: front.description, updatedAt: new Date().toISOString() });
      fs.rmSync(tmp, { recursive: true, force: true });
    } catch (e) { report.errors.push(`${z}: ${e.message}`); }
  }
} else {
  const src = findSynced();
  if (!src) {
    console.error('Could not find Claude Code\'s copy of your skills (~/.claude/skills/synced/).\n' +
      'Open Claude Code signed in with your Claude account once, or download the skill ZIPs from Claude and run:\n  npm run sync -- --zip <file.zip>');
    process.exit(1);
  }
  report.source = src;
  const manifest = readJSON(path.join(src, 'manifest.json'));
  if (manifest?.skills) {
    const own = manifest.skills.filter(s => s.isOwn);
    for (const s of own) take(s.name, path.join(src, s.name), s);
    const inAccount = new Set(own.map(s => s.name));
    for (const d of fs.readdirSync(SKILLS_DIR)) if (!inAccount.has(d) && !ignore.has(d)) report.notInAccount.push(d);
  } else {
    for (const d of fs.readdirSync(src, { withFileTypes: true })) if (d.isDirectory()) take(d.name, path.join(src, d.name), {});
  }
}

if (!DRY) fs.writeFileSync(path.join(ROOT, 'sync-report.json'), JSON.stringify(report, null, 2) + '\n');
const line = (label, list) => list.length && console.log(`${label} (${list.length}): ${list.join(', ')}`);
console.log(`${DRY ? 'Dry run. ' : ''}Source: ${report.source}`);
line('New', report.added); line('Updated', report.updated); line('Unchanged', report.unchanged);
line('In the repo but not in your account', report.notInAccount); line('Listed but not downloaded yet', report.missing);
if (report.privacy.length) { console.log(`Check before publishing (${report.privacy.length}):`); for (const p of report.privacy) console.log(`  ${p.skill}/${p.file}:${p.line}  ${p.what}: ${p.text}`); }
for (const e of report.errors) console.log(`Error: ${e}`);
const drafts = fs.readdirSync(META_DIR).map(f => readJSON(path.join(META_DIR, f))).filter(m => m?.needsReview?.length).map(m => m.name);
if (drafts.length) console.log(`Need details before they go live: ${drafts.join(', ')}`);
