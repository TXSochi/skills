// Reads skills/ and meta/ into one list. Shared by build.mjs and sync-from-claude.mjs.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import YAML from 'yaml';

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
export const SKILLS_DIR = path.join(ROOT, 'skills');
export const META_DIR = path.join(ROOT, 'meta');
export const PREVIEWS_DIR = path.join(ROOT, 'previews');

export function readJSON(file, fallback = null) {
  try { return JSON.parse(fs.readFileSync(file, 'utf8')); } catch { return fallback; }
}

export function parseSkillMd(text) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/);
  if (!m) return { data: {}, body: text };
  let data = {};
  try { data = YAML.parse(m[1]) || {}; } catch { data = {}; }
  return { data, body: text.slice(m[0].length) };
}

export function listFiles(dir, base = dir) {
  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
    if (entry.name === '.DS_Store' || entry.name === 'Thumbs.db') continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...listFiles(full, base));
    else out.push({ rel: path.relative(base, full).split(path.sep).join('/'), full, size: fs.statSync(full).size });
  }
  return out;
}

export function loadSkills() {
  const names = fs.existsSync(SKILLS_DIR)
    ? fs.readdirSync(SKILLS_DIR, { withFileTypes: true }).filter(d => d.isDirectory()).map(d => d.name).sort()
    : [];
  return names.map(name => {
    const dir = path.join(SKILLS_DIR, name);
    const mdPath = path.join(dir, 'SKILL.md');
    const raw = fs.existsSync(mdPath) ? fs.readFileSync(mdPath, 'utf8') : '';
    const { data, body } = parseSkillMd(raw);
    const meta = readJSON(path.join(META_DIR, `${name}.json`), {});
    const files = listFiles(dir);
    return {
      name,
      dir,
      raw,
      body,
      front: data,
      meta: { status: 'draft', category: 'house', origin: 'own', examples: [], needs: [], previews: [], credits: [], ...meta },
      files,
      size: files.reduce((s, f) => s + f.size, 0),
    };
  });
}
