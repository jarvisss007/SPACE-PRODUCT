// Fast checks on the built site (docs/), run before every push and in CI before the browser checks:
//   1. every inline <script> parses as JavaScript (a stray newline or quote fails here, not on a phone);
//   2. every link or file reference to this site points at a file that exists;
//   3. every data file the pages or build read is valid JSON;
//   4. the service worker's cache list names only files that exist.
// Run:  node tools/check_build.mjs        (exit code 1 on any problem)
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')), '..');
const WEB = path.join(ROOT, 'docs');
const bad = [];
const pages = fs.readdirSync(WEB).filter(f => f.endsWith('.html'));
let scripts = 0, links = 0;
for (const f of pages) {
  const html = fs.readFileSync(path.join(WEB, f), 'utf8');
  const left = html.match(/\/\*golapada-(lib|road|panchang|moon|planets)[:*][^/]*\//);
  if (left) bad.push(`${f}: build marker left unfilled: ${left[0]}`);
  // 1. inline scripts (not JSON-LD or other data blocks)
  for (const m of html.matchAll(/<script(\s[^>]*)?>([\s\S]*?)<\/script>/gi)) {
    const attrs = m[1] || '', code = m[2];
    if (/\bsrc=/.test(attrs) || /type=["']?(application\/(ld\+)?json|text\/plain)/i.test(attrs) || !code.trim()) continue;
    scripts++;
    try { new vm.Script(code, { filename: f }); }
    catch (e) {
      const line = (e.stack || '').split('\n')[1] || '';
      bad.push(`${f}: JavaScript does not parse: ${e.message} ${line.trim()}`);
    }
  }
  // 2. internal links and files: href/src to a relative path on this site
  for (const m of html.matchAll(/\b(?:href|src)=["']([^"'#?]+)(?:[#?][^"']*)?["']/gi)) {
    const u = m[1];
    if (/^(https?:|mailto:|tel:|data:|javascript:|blob:|\/\/)/i.test(u) || u.includes('${') || u === '.' || u === './') continue;
    links++;
    const target = path.join(WEB, decodeURIComponent(u));
    if (!fs.existsSync(target)) bad.push(`${f}: broken link to ${u}`);
  }
}
// 3. JSON data files
const jsonDirs = ['data', 'simple', 'quizzes', 'lessons'].map(d => path.join(ROOT, d));
let jsonFiles = 0;
for (const dir of jsonDirs) {
  if (!fs.existsSync(dir)) continue;
  for (const f of fs.readdirSync(dir)) {
    if (!f.endsWith('.json')) continue;
    jsonFiles++;
    try { JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')); } catch (e) { bad.push(`${path.basename(dir)}/${f}: not valid JSON: ${e.message}`); }
  }
}
try { JSON.parse(fs.readFileSync(path.join(WEB, 'manifest.webmanifest'), 'utf8')); } catch (e) { bad.push(`manifest.webmanifest: ${e.message}`); }
// 4. service worker cache list
const sw = fs.readFileSync(path.join(WEB, 'sw.js'), 'utf8');
try { new vm.Script(sw, { filename: 'sw.js' }); } catch (e) { bad.push(`sw.js: does not parse: ${e.message}`); }
const list = JSON.parse((sw.match(/PAGES=(\[[^\]]*\])/) || [, '[]'])[1]);
for (const p of list) if (p !== './' && !fs.existsSync(path.join(WEB, p))) bad.push(`sw.js caches a missing file: ${p}`);

console.log(`check_build: ${pages.length} pages, ${scripts} scripts parsed, ${links} internal links, ${jsonFiles} data files, ${list.length} cached files`);
if (bad.length) { console.error(`\n${bad.length} problem(s):\n` + bad.map(b => '  - ' + b).join('\n')); process.exit(1); }
console.log('check_build: all good');
