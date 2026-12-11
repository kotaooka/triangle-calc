from playwright.sync_api import sync_playwright
from qcw_shot import OUT, open_page, serve

URL = serve()


def open_at(b, path='index.html', **ctx):
    pg = open_page(b, URL + path, 'Triangle' if path.startswith('en/') else '三角形', '120', **ctx)
    pg.click('#g-example'); pg.wait_for_timeout(300)
    return pg


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = open_at(b, viewport={'width': 1100, 'height': 900}, color_scheme='light')
    pg.click('#g-example'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'general.png'), full_page=False)
    pg.click('nav.tabs button[data-tab="right"]'); pg.click('#r-example'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'right.png'), full_page=False)
    pg.click('nav.tabs button[data-tab="coord"]'); pg.click('#c-example'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'coord.png'), full_page=False)
    m = open_at(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme='dark')
    m.click('#g-example'); m.wait_for_timeout(300)
    m.evaluate("window.scrollTo(0, document.getElementById('g-fig').getBoundingClientRect().top + scrollY - document.querySelector('header.top').offsetHeight - 12)")
    m.wait_for_timeout(300)
    m.screenshot(path=str(OUT / 'mobile.png'))
    pg = open_at(b, 'en/index.html', viewport={'width': 1100, 'height': 900}, color_scheme='light')
    pg.click('#g-example'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'en-general.png'), full_page=False)
    pg.click('nav.tabs button[data-tab="right"]'); pg.click('#r-example'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'en-right.png'), full_page=False)
    pg.click('nav.tabs button[data-tab="coord"]'); pg.click('#c-example'); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / 'en-coord.png'), full_page=False)
    m = open_at(b, 'en/index.html', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme='dark')
    m.click('#g-example'); m.wait_for_timeout(300)
    m.evaluate("window.scrollTo(0, document.getElementById('g-fig').getBoundingClientRect().top + scrollY - document.querySelector('header.top').offsetHeight - 12)")
    m.wait_for_timeout(300)
    m.screenshot(path=str(OUT / 'en-mobile.png'))
    b.close()
print('docs/screenshots/ に保存しました')
