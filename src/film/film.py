# Films the Slow Reading Club demo page, scene by scene, as JPEG frames (30 fps), using the page's own tools.
import os, shutil, math, random
from playwright.sync_api import sync_playwright
random.seed(3)
B = 'http://127.0.0.1:8790/'
OUT = '/home/claude/film'
F = '/home/claude/fonts/node_modules/@fontsource'
FONTS = {  # family, style -> file
    ('IM Fell English', 'normal'): f'{F}/im-fell-english/files/im-fell-english-latin-400-normal.woff2',
    ('IM Fell English', 'italic'): f'{F}/im-fell-english/files/im-fell-english-latin-400-italic.woff2',
    ('IM Fell English SC', 'normal'): f'{F}/im-fell-english-sc/files/im-fell-english-sc-latin-400-normal.woff2',
    ('IM Fell DW Pica', 'normal'): f'{F}/im-fell-dw-pica/files/im-fell-dw-pica-latin-400-normal.woff2',
    ('IM Fell DW Pica', 'italic'): f'{F}/im-fell-dw-pica/files/im-fell-dw-pica-latin-400-italic.woff2',
}
CSS = ''.join(f'@font-face{{font-family:"{fam}";font-style:{st};font-weight:400;font-display:block;src:url(https://fonts.gstatic.com/local/{os.path.basename(p)}) format("woff2")}}' for (fam, st), p in FONTS.items())
CURSOR = """(() => { const c = document.createElement('div'); c.id = '__cur';
  c.style.cssText = 'position:fixed;z-index:99;width:9px;height:9px;margin:-4px 0 0 -4px;border-radius:50%;background:rgba(40,36,32,.55);pointer-events:none;left:-20px;top:-20px';
  document.body.appendChild(c); addEventListener('pointermove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true); })()"""

class Reel:
    def __init__(s, pg): s.pg, s.scene, s.n = pg, None, 0
    def start(s, name):
        s.scene = f'{OUT}/{name}'; shutil.rmtree(s.scene, ignore_errors=True); os.makedirs(s.scene); s.n = 0
    def shot(s, hold=1):
        f = f'{s.scene}/{s.n:05d}.jpg'; s.pg.screenshot(path=f, type='jpeg', quality=92); s.n += 1
        for _ in range(hold - 1): shutil.copyfile(f, f'{s.scene}/{s.n:05d}.jpg'); s.n += 1
    def hold(s, secs): s.shot(max(1, round(secs * 30)))
    def move(s, x, y, steps=8):
        p = s.pg; cx, cy = getattr(s, 'cx', 640), getattr(s, 'cy', 400)
        for k in range(1, steps + 1):
            t = k / steps; e = t * t * (3 - 2 * t)
            p.mouse.move(cx + (x - cx) * e, cy + (y - cy) * e); s.shot()
        s.cx, s.cy = x, y
    def draw(s, pts):
        p = s.pg; s.move(*pts[0]); p.mouse.down()
        for x, y in pts[1:]: p.mouse.move(x, y); s.shot()
        p.mouse.up(); s.cx, s.cy = pts[-1]; s.shot()
    def click(s, sel):
        b = s.pg.locator(sel).bounding_box(); s.move(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, 10); s.pg.mouse.down(); s.shot(); s.pg.mouse.up(); s.shot(2)
    def scroll_to(s, y, frames=40):
        y0 = s.pg.evaluate('scrollY')
        for k in range(1, frames + 1):
            t = k / frames; e = t * t * (3 - 2 * t); s.pg.evaluate(f'scrollTo(0,{y0 + (y - y0) * e})'); s.shot()
    def type(s, text, per=2):
        for ch in text: s.pg.keyboard.type(ch); s.shot(per)

def rects(pg, ph):
    return pg.evaluate(r"""(ph) => { for (const p of document.querySelectorAll('#text p')) { const t = p.textContent, i = t.indexOf(ph); if (i < 0) continue;
      const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT); let n = 0, r = document.createRange(), s = false;
      while (w.nextNode()) { const node = w.currentNode, L = node.data.length; if (!s && i < n + L) { r.setStart(node, i - n); s = true; } if (s && i + ph.length <= n + L) { r.setEnd(node, i + ph.length - n); break; } n += L; }
      window.__r = r; return [...r.getClientRects()].filter(x => x.width > 2).map(x => [x.left, x.top, x.right, x.bottom]); } }""", ph)
def ytop(pg, ph, at=260):
    return pg.evaluate("""([ph, at]) => { for (const p of document.querySelectorAll('#text p')) if (p.textContent.includes(ph)) { const r = p.getBoundingClientRect(), i = p.textContent.indexOf(ph); return scrollY + r.top + (i / p.textContent.length) * r.height - at; } }""", [ph, at])

def setup(ctx):
    def css(route): route.fulfill(status=200, content_type='text/css', body=CSS)
    def font(route): route.fulfill(status=200, content_type='font/woff2', path=next(p for p in FONTS.values() if route.request.url.endswith(os.path.basename(p))))
    ctx.route('https://fonts.googleapis.com/**', css); ctx.route('https://fonts.gstatic.com/local/**', font)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}); ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=B.rstrip('/'))
    setup(ctx); pg = ctx.new_page(); r = Reel(pg)
    pg.goto(B); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(900); pg.evaluate(CURSOR)
    assert pg.evaluate('document.fonts.check("16px \\"IM Fell English\\"")'), 'fonts missing'

    r.start('s1_open')                       # the first leaf, then down to an earlier reader's marks
    r.hold(2.2); r.scroll_to(ytop(pg, 'What is the right way', 200), 75); r.hold(2.0)

    r.start('s2_ink')                        # take up the pen and underline
    r.click('#pen'); r.hold(.3)
    ph = 'The only advice' if False else 'And is it pleasure, or profit'
    rc = rects(pg, ph)
    for (l, t, rr, bb) in rc:
        n = int((rr - l) / 6) + 2
        r.draw([(l - 2 + (rr - l + 4) * k / (n - 1), bb + 1.6 + .8 * math.sin(k * 1.2)) for k in range(n)])
    r.hold(1.4); r.click('#pen'); r.hold(.4)

    r.start('s3_wash')                       # select words, choose the wash from the margin
    rc = rects(pg, 'I will lay before you some of the thoughts that have come to me')
    l, t, rr, bb = rc[0]; r.move(l + 1, (t + bb) / 2, 12); pg.mouse.down()
    lst = rc[-1]
    for k in range(1, 26): t2 = k / 25; pg.mouse.move(l + (lst[2] - l) * t2 if len(rc) == 1 else l + (rr - l) * min(1, t2 * 1.6), (t + bb) / 2 + ((lst[1] + lst[3]) / 2 - (t + bb) / 2) * t2); r.shot()
    pg.mouse.move(lst[2] - 1, (lst[1] + lst[3]) / 2); pg.mouse.up(); r.shot(); r.hold(.8)
    r.click('#hl'); r.hold(1.6)

    r.start('s4_note')                       # a note in the margin, with its capitulum
    rc = rects(pg, 'you will notice the note of interrogation')
    pg.evaluate("(()=>{const s=getSelection(); s.removeAllRanges(); s.addRange(window.__r)})()"); r.hold(.6)
    r.click('#nt'); r.hold(.3); r.type('Woolf asks; she will not tell', 2); pg.keyboard.press('Enter'); r.shot(); r.hold(1.8)

    r.start('s5_pass')                       # pass the copy, with an inscription
    r.click('#passb'); r.hold(.3); r.type('For A., to read slowly', 2); r.hold(.4); r.click('#copyl'); r.hold(1.3)
    link = pg.evaluate('navigator.clipboard.readText()')

    r.start('s6_friend')                     # the friend opens it: the inscription, then everyone's marks
    f = ctx.new_page(); f.goto(link); f.wait_for_timeout(900); f.evaluate(CURSOR); r.pg = f
    r.hold(2.2); r.scroll_to(ytop(f, 'What is the right way', 200), 60); r.hold(1.6)
    r.scroll_to(f.evaluate("document.querySelector('.colo').getBoundingClientRect().top + scrollY - 300"), 70); r.hold(2.6)
    print('link', link)
    b.close()
