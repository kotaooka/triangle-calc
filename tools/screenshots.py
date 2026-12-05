import sys, re
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'docs' / 'screenshots'
FONT_DIR = Path(sys.argv[1] if len(sys.argv) > 1 else 'fonts')
URL = 'http://localhost:8765/index.html'

def font_css():
    css = ''
    for pkg, files in [('biz-udpgothic', ['400.css', '700.css']), ('ibm-plex-mono', ['500.css'])]:
        base = next(FONT_DIR.glob(f'fontsource-{pkg}-*/package'))
        for f in files:
            css += re.sub(r'url\(\./files/([^)]+)\)', lambda m: f'url(https://fonts.local/{pkg}/{m.group(1)})', (base / f).read_text(encoding='utf-8'))
    return css

def route_fonts(page):
    css = font_css()
    page.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=css))
    def serve(r):
        pkg, name = r.request.url.split('https://fonts.local/')[1].split('/', 1)
        path = next(FONT_DIR.glob(f'fontsource-{pkg}-*/package/files')) / name
        r.fulfill(status=200, content_type='font/woff2' if name.endswith('woff2') else 'font/woff', body=path.read_bytes())
    page.route('https://fonts.local/**', serve)

def open_page(b, **ctx):
    pg = b.new_context(service_workers='block', **ctx).new_page()
    route_fonts(pg)
    pg.goto(URL); pg.wait_for_load_state('networkidle')
    ok = pg.evaluate("""async () => { await document.fonts.ready;
        return [document.fonts.check("15px 'BIZ UDPGothic'", "三角形"), document.fonts.check("15px 'IBM Plex Mono'", "120")]; }""")
    assert all(ok), f'フォント未読込: {ok}'
    pg.click('#g-example'); pg.wait_for_timeout(300)
    return pg

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = open_page(b, viewport={'width': 1100, 'height': 900}, color_scheme='light')
    pg.click('#g-example'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'general.png'), full_page=False)
    # SNS 共有用の og.png（1200×630、地の色 #1d5c96）。図の色はページの変数をそのまま写す
    svg = pg.evaluate("document.querySelector('#g-fig svg').outerHTML")
    css_vars = pg.evaluate("""() => { const cs = getComputedStyle(document.documentElement);
        return [...new Set(document.querySelector('#g-fig').innerHTML.match(/--[a-z0-9-]+/g) || [])].map(v => v + ':' + cs.getPropertyValue(v)).join(';'); }""")
    o = b.new_context(viewport={'width': 1200, 'height': 630}, service_workers='block').new_page()
    route_fonts(o)
    o.set_content(f"""<html><head><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=BIZ+UDPGothic:wght@400;700&family=IBM+Plex+Mono:wght@500">
      <style>:root{{{css_vars}}} .t-num,text{{font-family:'IBM Plex Mono'}} svg{{display:block;width:100%;height:auto;max-height:520px}}</style></head>
      <body style="margin:0;width:1200px;height:630px;background:linear-gradient(#1d5c96,#1a5388);font-family:'BIZ UDPGothic';color:#fff;display:flex;align-items:center;gap:40px;padding:0 64px;box-sizing:border-box">
      <div style="flex:0 0 430px"><div style="font-size:26px;opacity:.85">QC Workbench</div>
      <div style="font-size:52px;font-weight:700;line-height:1.25;margin:14px 0 22px">三角形計算機</div>
      <div style="font-size:24px;line-height:1.6;opacity:.92">辺と角度から三角形を解き、<br>勾配・テーパー・座標も求める</div></div>
      <div style="flex:1;background:#fff;color:#15212c;border-radius:16px;padding:14px">{svg}</div></body></html>""")
    o.wait_for_load_state('networkidle'); o.evaluate("document.fonts.ready"); o.wait_for_timeout(300)
    o.screenshot(path=str(ROOT / 'og.png'))
    pg.click('nav.tabs button[data-tab="right"]'); pg.click('#r-example'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'right.png'), full_page=False)
    pg.click('nav.tabs button[data-tab="coord"]'); pg.click('#c-example'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'coord.png'), full_page=False)
    m = open_page(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme='dark')
    m.click('#g-example'); m.wait_for_timeout(300)
    m.evaluate("window.scrollTo(0, document.getElementById('g-fig').getBoundingClientRect().top + scrollY - document.querySelector('header.top').offsetHeight - 12)")
    m.wait_for_timeout(300)
    m.screenshot(path=str(OUT / 'mobile.png'))
    b.close()
print('docs/screenshots/ と og.png に保存しました')
