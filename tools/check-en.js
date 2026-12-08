// 英語版の画面の確認（Playwright）：日本語版と英語版に同じ入力を入れて数値が一致すること、
// 全部のタブ・点の数・解の切り替え・不正な入力・ボタン・ドラッグのあとで英語版に日本語が残らないこと、言語のリンク
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const { JA } = require('./make-en');

const ROOT = path.resolve(__dirname, '..');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
const KEY = 'sankaku-inputs';
const TABS = ['general', 'right', 'coord'];

function serve() {
  const srv = http.createServer((req, res) => {
    let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (p.endsWith('/')) p += 'index.html';
    const f = path.join(ROOT, p);
    if (!f.startsWith(ROOT) || !fs.existsSync(f)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
    res.end(fs.readFileSync(f));
  });
  return new Promise(r => srv.listen(0, '127.0.0.1', () => r(srv)));
}

const EMPTY = { 'g-a': '', 'g-b': '', 'g-c': '', 'g-A': '', 'g-B': '', 'g-C': '', 'r-x': '', 'r-y': '', 'r-h': '', 'r-t': '', 'r-g': '', 't-D': '', 't-d': '', 't-L': '', 't-a': '', 'c-ax': '', 'c-ay': '', 'c-bx': '', 'c-by': '', 'c-cx': '', 'c-cy': '' };
const st = (v, cMode = 3, DIG = 4) => ({ v: { ...EMPTY, ...v }, cMode, DIG });
const CASES = [
  st({ 'g-b': '120', 'g-c': '85', 'g-A': '35', 'r-x': '50', 'r-t': '15', 't-D': '20', 't-d': '15', 't-L': '40', 'c-ax': '0', 'c-ay': '0', 'c-bx': '100', 'c-by': '20', 'c-cx': '40', 'c-cy': '70' }),
  st({ 'g-a': '3', 'g-b': '4', 'g-c': '5', 'r-x': '3', 'r-y': '4', 't-d': '15', 't-L': '40', 't-a': '7°9′10″', 'c-ax': '1', 'c-ay': '1', 'c-bx': '1', 'c-by': '5' }, 2, 6),
  st({ 'g-a': '8', 'g-b': '10', 'g-A': '40', 'r-h': '10', 'r-g': '12.5', 't-D': '10.2', 't-d': '10', 't-L': '10', 'c-ax': '0', 'c-ay': '0', 'c-bx': '-1', 'c-by': '-1' }, 2, 2),
  st({ 'g-a': '10', 'g-B': '35度30分', 'g-C': '６０', 'r-y': '1', 'r-t': '45 0 0', 't-D': '20', 't-L': '40', 't-a': '3' }, 3, 8),
  st({ 'g-a': '1', 'g-b': '2', 'g-c': '3', 'r-x': '5', 'r-h': '4', 't-D': '10', 't-d': '15', 't-L': '40', 'c-ax': '0', 'c-ay': '0', 'c-bx': '1', 'c-by': '1', 'c-cx': '2', 'c-cy': '2' }),
  st({ 'g-A': '60', 'g-B': '60', 'g-C': '60', 'r-t': '30', 't-D': '10', 't-d': '9', 't-L': '1', 't-a': '5', 'c-ax': '0', 'c-ay': '0', 'c-bx': '0', 'c-by': '0', 'c-cx': '2', 'c-cy': '2' }),
  st({ 'g-a': 'x', 'g-b': '35 70', 'g-c': '-1', 'r-x': '12a', 'r-t': '90', 'r-g': '5', 't-D': 'abc', 'c-ax': 'q', 'c-ay': '0' }),
  st({ 'g-a': '4', 'g-b': '10', 'g-A': '40', 'r-x': '5', 'r-g': '-3', 't-D': '20', 't-d': '19', 't-L': '40', 't-a': '170', 'c-ax': '0', 'c-ay': '0', 'c-bx': '3' }),
  st({ 'g-a': '5', 'g-B': '100', 'g-C': '80', 'r-x': '3', 'r-y': '4', 'r-h': '5', 'c-ax': '0', 'c-ay': '0', 'c-bx': '0', 'c-by': '0' }, 2),
  st({ 'g-a': '5', 'g-b': '10', 'g-A': '30', 'r-t': '30', 't-D': '20', 't-d': '15', 't-L': '40', 't-a': '5' }),
];

// 数値だけを取り出して比べる（文の訳や空白の違いは見ない）
async function state(page) {
  return page.evaluate(() => {
    const nums = s => (s.match(/-?\d+(?:\.\d+)?/g) || []).join(' ');
    return {
      // 点の名前（P1 など）は数値に数えない（英語版は点の並びの P1→P2→P3 を見出しに書くため）
      res: [...document.querySelectorAll('.res-wrap td')].map(td => nums(td.textContent.replace(/P\d/g, ''))),
      ph: [...document.querySelectorAll('input[type="text"]')].map(i => i.placeholder),
      val: [...document.querySelectorAll('input[type="text"]')].map(i => i.value),
      bad: [...document.querySelectorAll('input.bad')].map(i => i.id),
      msg: [...document.querySelectorAll('[id$="-msg"] .msg')].map(m => m.className),
      sol: [...document.querySelectorAll('#g-sol button')].map(b => nums(b.textContent)),
      // 図の中の数値（値が足りないときの案内の文は除く）
      fig: [...document.querySelectorAll('.figure')].filter(f => f.querySelector('.hd')).flatMap(f => [...f.querySelectorAll('svg text')].map(t => nums(t.textContent))).join('|'),
    };
  });
}

async function leftovers(page) {
  return page.evaluate(re => {
    const ja = new RegExp(re);
    const out = [];
    const text = document.body.innerText.replace('日本語', '');
    text.split('\n').forEach(l => { if (ja.test(l)) out.push(l); });
    document.querySelectorAll('[aria-label],[title],[placeholder],[alt]').forEach(el => {
      for (const a of ['aria-label', 'title', 'placeholder', 'alt']) { const v = el.getAttribute(a); if (v && ja.test(v)) out.push(`${a}=${v}`); }
    });
    document.querySelectorAll('svg title, svg text, option').forEach(el => { if (ja.test(el.textContent)) out.push(el.textContent); });
    if (ja.test(document.title)) out.push(document.title);
    return out;
  }, JA.source);
}

(async () => {
  const srv = await serve();
  const base = `http://127.0.0.1:${srv.address().port}/`;
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ serviceWorkers: 'block' });
  const errors = [];
  const problems = [];
  const open = async (url, saved, tab) => {
    const page = await ctx.newPage();
    page.on('pageerror', e => errors.push(`${url}: ${e.message}`));
    page.on('console', m => { if (m.type() === 'error') errors.push(`${url}: ${m.text()}`); });
    await page.goto(base);
    await page.evaluate(([k, v, t]) => { localStorage.setItem(k, JSON.stringify(v)); localStorage.setItem('sankaku-tab', JSON.stringify(t)); }, [KEY, saved, tab]);
    await page.goto(base + url);
    return page;
  };
  const noJa = async (page, what) => {
    const left = await leftovers(page);
    if (left.length) problems.push(`英語版に日本語が残る（${what}）: ${left.join(' | ')}`);
  };
  let compared = 0;
  for (const [ci, saved] of CASES.entries()) {
    for (const tab of TABS) {
      const ja = await open('', saved, tab), en = await open('en/', saved, tab);
      const a = await state(ja), b = await state(en);
      if (JSON.stringify(a) !== JSON.stringify(b)) problems.push(`数値が違う（例 ${ci}・${tab}）\n  ja ${JSON.stringify(a)}\n  en ${JSON.stringify(b)}`);
      compared++;
      await noJa(en, `例 ${ci}・${tab}`);
      if (tab === 'general' && (await en.$$('#g-sol button')).length === 2) {
        await ja.click('#g-sol button[data-sol="1"]'); await en.click('#g-sol button[data-sol="1"]');
        if (JSON.stringify(await state(ja)) !== JSON.stringify(await state(en))) problems.push(`解2 の数値が違う（例 ${ci}）`);
        await noJa(en, `例 ${ci}・解2`);
        compared++;
      }
      if (tab === 'coord') {
        const other = saved.cMode === 2 ? '3' : '2';
        await ja.click(`#c-mode button[data-v="${other}"]`); await en.click(`#c-mode button[data-v="${other}"]`);
        if (JSON.stringify(await state(ja)) !== JSON.stringify(await state(en))) problems.push(`点の数 ${other} の数値が違う（例 ${ci}）`);
        await noJa(en, `例 ${ci}・${other}点`);
        compared++;
      }
      await ja.close(); await en.close();
    }
  }

  // ボタン・ドラッグ・桁数・表示切替のあと
  const en = await open('en/', CASES[0], 'general');
  const ja = await open('', CASES[0], 'general');
  for (const tab of TABS) {
    for (const pg of [ja, en]) await pg.click(`nav.tabs button[data-tab="${tab}"]`);
    const p = tab[0];
    const steps = [`#${p}-clear`, `#${p}-example`, `[data-copy="${p}"]`, `#${p}-clear`, `[data-copy="${p}"]`, `#${p}-example`];
    for (const b of steps) {
      for (const pg of [ja, en]) await pg.click(b);
      await noJa(en, `${tab}・${b} の後`);
    }
    // 頂点をドラッグする（同じ位置へ動かして、日英で入力の値が同じになること）
    for (const pg of [ja, en]) {
      const h = await pg.$(`#${p}-fig .hd[data-v="${tab === 'right' ? 2 : 0}"]`);
      const bb = await h.boundingBox();
      await pg.mouse.move(bb.x + bb.width / 2, bb.y + bb.height / 2);
      await pg.mouse.down();
      await pg.mouse.move(bb.x + bb.width / 2 + 30, bb.y + bb.height / 2 - 20, { steps: 5 });
      await pg.mouse.up();
    }
    if (JSON.stringify(await state(ja)) !== JSON.stringify(await state(en))) problems.push(`ドラッグの後の数値が違う（${tab}）`);
    await noJa(en, `${tab}・ドラッグの後`);
    for (const d of ['2', '8']) {
      for (const pg of [ja, en]) await pg.selectOption('#digits', d);
      if (JSON.stringify(await state(ja)) !== JSON.stringify(await state(en))) problems.push(`桁数 ${d} の数値が違う（${tab}）`);
    }
  }
  const themes = [];
  for (let i = 0; i < 3; i++) {
    await en.click('#themeBtn');
    themes.push(await en.evaluate(() => document.getElementById('themeBtn').textContent));
    await noJa(en, '表示切替の後');
  }
  if (themes.join() !== 'Theme: Light,Theme: Dark,Theme: Auto') problems.push('表示切替の文言が違う: ' + themes);
  const link = await en.evaluate(() => { const a = document.querySelector('a.lang'); return [a.getAttribute('href'), a.textContent, a.getAttribute('hreflang'), a.getAttribute('lang'), document.querySelector('a.home').getAttribute('href')]; });
  if (link.join() !== '../,日本語,ja,ja,https://kotaooka.github.io/qc-workbench/en/') problems.push('英語版の言語のリンクが違う: ' + link);
  const jlink = await ja.evaluate(() => { const a = document.querySelector('a.lang'); return [a.getAttribute('href'), a.textContent, a.getAttribute('hreflang'), a.getAttribute('lang')]; });
  if (jlink.join() !== 'en/,English,en,en') problems.push('日本語版の言語のリンクが違う: ' + jlink);
  await browser.close();
  srv.close();
  errors.forEach(e => problems.push('コンソールのエラー ' + e));
  console.log(`日英の数値の比較 ${compared} 組（入力 ${CASES.length} 例 × タブ 3 つ、解の切り替え・点の数の切り替えを含む）、ボタン・ドラッグ・桁数・表示切替の後の表示を確認`);
  if (problems.length) { problems.forEach(p => console.log('✕ ' + p)); process.exit(1); }
  console.log('問題なし');
})();
