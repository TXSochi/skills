// Password pop-up in front of the whole site.
// The password lives only in the Vercel environment variable SITE_PASSWORD
// (Project Settings › Environment Variables). It is never in this repo.
// A correct entry sets an HttpOnly cookie holding a hash of the password, so
// changing SITE_PASSWORD signs everyone out.
import { next } from '@vercel/functions';

export const config = {
  runtime: 'nodejs',
  // the gate's own fonts and styles stay reachable; everything else is checked
  matcher: ['/((?!assets/).*)'],
};

const COOKIE = 'mc_gate';
// trailingSlash is on in vercel.json, so post to the slash form and accept both.
const UNLOCK = '/__unlock/';
const MAX_AGE = 60 * 60 * 24 * 30; // 30 days

async function sha256(text) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
}
const token = pw => sha256(`mc-gate:v1:${pw}`);

function sameText(a, b) {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

function readCookie(request, name) {
  const raw = request.headers.get('cookie') || '';
  for (const part of raw.split(';')) {
    const i = part.indexOf('=');
    if (i > -1 && part.slice(0, i).trim() === name) return part.slice(i + 1).trim();
  }
  return '';
}

// only same-site paths, never another host
const safePath = p => (typeof p === 'string' && p.startsWith('/') && !p.startsWith('//') && !p.startsWith('/\\') ? p : '/');

const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function gate({ to, error, unset }) {
  const year = new Date().getFullYear();
  const body = `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Michael C · Private</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%23111'/%3E%3Cpath d='M19.5 6 12.5 26' stroke='%23e4002b' stroke-width='3.2' stroke-linecap='round'/%3E%3C/svg%3E">
<style>
@font-face{font-family:"Archivo";src:url("/assets/fonts/archivo.woff2") format("woff2");font-weight:100 900;font-stretch:62% 125%;font-display:swap}
@font-face{font-family:"Plex Mono";src:url("/assets/fonts/plex-mono-400.woff2") format("woff2");font-weight:400;font-display:swap}
:root{color-scheme:light dark;--bg:#fff;--ink:#111;--ink2:#4d4d4d;--mute:#6b6b6b;--line:rgba(17,17,17,.12);--raise:#f4f4f3;--red:#e4002b;--veil:rgba(255,255,255,.55);--ease:cubic-bezier(.22,1,.36,1)}
@media (prefers-color-scheme:dark){:root{--bg:#0e0e0e;--ink:#f2f2f2;--ink2:#b9b9b9;--mute:#8f8f8f;--line:rgba(242,242,242,.14);--raise:#191919;--red:#ff3d55;--veil:rgba(14,14,14,.6)}}
*{box-sizing:border-box}
html,body{height:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:400 16px/1.55 "Archivo",system-ui,sans-serif;-webkit-font-smoothing:antialiased;overflow:hidden}
.sl{font-style:normal;color:var(--red)}
.mono{font-family:"Plex Mono",ui-monospace,Menlo,Consolas,monospace}
/* the index, out of focus behind the pop-up */
.behind{position:fixed;inset:0;padding:96px max(4vw,16px) 0;filter:blur(14px);opacity:.9;pointer-events:none}
.behind-bar{max-width:1240px;margin:0 auto 32px;height:4px;background:var(--ink)}
.behind-grid{max-width:1240px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:32px 20px}
.behind-grid span{display:block;aspect-ratio:16/10;border-radius:8px;background:var(--raise);border:1px solid var(--line)}
.behind-grid span:nth-child(3n+1){background:var(--ink);opacity:.82}
.behind-grid span:nth-child(4n+2){background:linear-gradient(135deg,var(--raise),var(--line))}
.veil{position:fixed;inset:0;background:var(--veil)}
.wrap{position:relative;min-height:100%;display:grid;place-items:center;padding:24px 16px}
.pop{width:min(100%,420px);padding:32px 28px 24px;border:1px solid var(--line);border-radius:12px;background:var(--bg);box-shadow:0 24px 64px -24px rgba(0,0,0,.35);animation:rise .45s var(--ease) both}
@keyframes rise{from{opacity:0;transform:translateY(10px) scale(.98)}}
@media (prefers-reduced-motion:reduce){.pop{animation:none}}
.brand{display:flex;align-items:baseline;gap:8px;margin:0;font-weight:600;font-size:16px;white-space:nowrap}
.brand span{font-size:14px;color:var(--ink2)}
h1{margin:28px 0 0;font-weight:800;font-stretch:112%;font-size:34px;line-height:1.05;letter-spacing:-.03em}
.lede{margin:10px 0 0;font-size:15px;line-height:22px;color:var(--ink2)}
form{margin-top:24px}
label{display:block;margin-bottom:8px;font-size:13px;color:var(--mute)}
.field{display:flex;align-items:center;height:48px;border:1px solid var(--line);border-radius:8px;padding:0 6px 0 14px;transition:border-color .15s var(--ease)}
.field:focus-within{border-color:var(--ink)}
.field input{flex:1;min-width:0;border:0;outline:0;background:none;color:var(--ink);font:16px "Archivo",system-ui,sans-serif}
.show{flex:none;height:34px;padding:0 10px;border:0;border-radius:6px;background:none;color:var(--ink2);font:500 13px "Archivo",system-ui,sans-serif;cursor:pointer}
.show:hover{background:var(--raise);color:var(--ink)}
.err{margin:10px 0 0;font-size:14px;line-height:20px;color:var(--red)}
.go{width:100%;height:48px;margin-top:16px;border:1px solid var(--ink);border-radius:8px;background:var(--ink);color:var(--bg);font:500 15px "Archivo",system-ui,sans-serif;cursor:pointer;transition:opacity .15s var(--ease),transform .15s var(--ease)}
.go:hover{opacity:.86}.go:active{transform:scale(.98)}
.go:disabled{opacity:.4;cursor:not-allowed}
:focus-visible{outline:2px solid var(--red);outline-offset:2px}
.foot{margin:24px 0 0;padding-top:16px;border-top:1px solid var(--line);font-size:13px;color:var(--mute)}
.foot a{color:var(--ink2)}
</style>
</head>
<body>
<div class="behind" aria-hidden="true"><div class="behind-bar"></div><div class="behind-grid">${'<span></span>'.repeat(12)}</div></div>
<div class="veil" aria-hidden="true"></div>
<main class="wrap">
  <section class="pop" role="dialog" aria-modal="true" aria-labelledby="t">
    <p class="brand">Michael C <span class="mono"><i class="sl">/</i>projects &amp; skills</span></p>
    <h1 id="t">This index is private</h1>
    <p class="lede">${unset ? 'The password has not been set up yet.' : 'Enter the password to see the projects and skills.'}</p>
    <form method="post" action="${UNLOCK}">
      <input type="hidden" name="to" value="${esc(to)}">
      <label for="pw">Password</label>
      <div class="field">
        <input id="pw" name="password" type="password" autocomplete="current-password" autocapitalize="off" autocorrect="off" spellcheck="false" required autofocus${unset ? ' disabled' : ''}${error ? ' aria-invalid="true" aria-describedby="err"' : ''}>
        <button type="button" class="show" aria-controls="pw" aria-pressed="false">Show</button>
      </div>
      ${error ? '<p class="err" id="err" role="alert">That password is not right. Try again.</p>' : ''}
      <button class="go" type="submit"${unset ? ' disabled' : ''}>Unlock</button>
    </form>
    <p class="foot">© ${year} <a href="https://michaelc.site">Michael C</a></p>
  </section>
</main>
<script>
document.querySelector('.show').addEventListener('click', function () {
  var i = document.getElementById('pw'), on = i.type === 'password';
  i.type = on ? 'text' : 'password'; this.textContent = on ? 'Hide' : 'Show'; this.setAttribute('aria-pressed', on);
});
</script>
</body>
</html>`;
  return new Response(body, {
    status: 401,
    headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' },
  });
}

export default async function middleware(request) {
  const url = new URL(request.url);
  // Trim so a space or line break pasted into Vercel, or typed on a phone, doesn't lock you out.
  const secret = (process.env.SITE_PASSWORD || '').trim();

  if ((url.pathname === UNLOCK || url.pathname === '/__unlock') && request.method === 'POST') {
    let pw = '', to = '/';
    let parsed = false;
    try {
      // A browser form posts urlencoded text; read it as text so it works the same in every runtime.
      const type = request.headers.get('content-type') || '';
      const form = type.includes('multipart/') ? await request.formData() : new URLSearchParams(await request.text());
      pw = String(form.get('password') || '').trim();
      to = safePath(String(form.get('to') || '/'));
      parsed = true;
    } catch {}
    if (!secret) return gate({ to, unset: true });
    const ok = !!pw && sameText(await token(pw), await token(secret));
    // Never logs the password; only whether the form arrived and whether it matched.
    console.log(`unlock parsed=${parsed} received=${!!pw} match=${ok}`);
    if (!ok) return gate({ to, error: true });
    return new Response(null, {
      status: 303,
      headers: {
        location: to,
        'cache-control': 'no-store',
        'set-cookie': `${COOKIE}=${await token(secret)}; Path=/; Max-Age=${MAX_AGE}; HttpOnly; Secure; SameSite=Lax`,
      },
    });
  }

  if (secret && sameText(readCookie(request, COOKIE), await token(secret))) return next();

  return gate({ to: safePath(url.pathname + url.search), unset: !secret });
}
