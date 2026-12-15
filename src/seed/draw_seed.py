# Draws the demo's first-reader marks through the page's own pen, highlighter and note tools, then saves them.
# Made by Claude for the demo; replace with real readers' marks before launch (the club is AI-free).
import json, math, random, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0, '/home/claude/site/film'); from fonts_route import setup_fonts
random.seed(7)
URL = 'http://127.0.0.1:8790/'
MAN = json.load(open('/home/claude/site/seed/manicule_outline.json'))
FIND = r"""(ph) => {
  for (const p of document.querySelectorAll('#text p')) {
    const t = p.textContent, i = t.indexOf(ph); if (i < 0) continue;
    const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT); let n = 0, r = document.createRange(), s = false;
    while (w.nextNode()) { const node = w.currentNode, L = node.data.length;
      if (!s && i < n + L) { r.setStart(node, i - n); s = true; }
      if (s && i + ph.length <= n + L) { r.setEnd(node, i + ph.length - n); break; }
      n += L; }
    window.__r = r;
    return [...r.getClientRects()].filter(x => x.width > 2).map(x => [x.left, x.top, x.right, x.bottom]);
  }
  return null; }"""
J = lambda a: random.uniform(-a, a)

def goto(pg, ph):
    pg.evaluate("""(ph)=>{for(const p of document.querySelectorAll('#text p')){if(p.textContent.includes(ph)){const r=p.getBoundingClientRect(); const i=p.textContent.indexOf(ph); scrollTo(0, scrollY + r.top + (i/p.textContent.length)*r.height - 330); return}}}""", ph)
    pg.wait_for_timeout(150)
    r = pg.evaluate(FIND, ph); assert r, ph; return r
def cols(pg): return pg.evaluate("(()=>{const r=document.getElementById('text').getBoundingClientRect();return [r.left,r.right]})()")
def pen(pg, kind):
    if not pg.evaluate('document.getElementById("leaf").classList.contains("drawing")'): pg.click('#pen')
    pg.click(f'[data-pen={kind}]')
def penoff(pg):
    if pg.evaluate('document.getElementById("leaf").classList.contains("drawing")'): pg.click('#pen')
def stroke(pg, pts):
    pg.mouse.move(*pts[0]); pg.mouse.down()
    for x, y in pts[1:]: pg.mouse.move(x, y)
    pg.mouse.up(); pg.wait_for_timeout(40)

# ---- marks ----
def underline(pg, rects, wave=0.0, double=False):
    for (l, t, r, b) in rects:
        n = int((r - l) / 7) + 2
        stroke(pg, [(l - 2 + (r - l + 4) * k / (n - 1), b + 1.5 + wave * math.sin(k * 1.3) + J(.4)) for k in range(n)])
        if double: stroke(pg, [(l + (r - l) * k / (n - 1), b + 4.5 + J(.4)) for k in range(n)])
def circle(pg, rect):
    l, t, r, b = rect; cx, cy, rx, ry = (l + r) / 2, (t + b) / 2 + 1, (r - l) / 2 + 7, (b - t) / 2 + 4
    a0 = -2.4; stroke(pg, [(cx + rx * math.cos(a0 + 2 * math.pi * 1.08 * k / 40) + J(.6), cy + ry * math.sin(a0 + 2 * math.pi * 1.08 * k / 40) + J(.6)) for k in range(41)])
def bracket(pg, rects, side):
    L, R = cols(pg); top, bot = rects[0][1] - 2, rects[-1][3] + 2
    if side == 'l': x = L - 16; stroke(pg, [(x + 6, top), (x, top + 3)] + [(x + J(.5), top + 3 + (bot - top - 6) * k / 14) for k in range(15)] + [(x + 6, bot)])
    else: x = R + 12; stroke(pg, [(x - 5, top), (x, top + 3)] + [(x + J(.5), top + 3 + (bot - top - 6) * k / 14) for k in range(15)] + [(x - 5, bot)])
def brace(pg, rects, side='r'):
    L, R = cols(pg); top, bot = rects[0][1] - 1, rects[-1][3] + 1; mid = (top + bot) / 2; s = 1 if side == 'r' else -1
    x = (R + 10) if side == 'r' else (L - 10); h = bot - top; pts = []
    for k in range(41):
        u = k / 40; y = top + h * u
        bulge = (1 - abs(math.cos(math.pi * u))) * 0  # straight arms
        dx = 6 * (math.sin(math.pi * u) ** 0.15) if u not in (0, 1) else 0
        tip = 9 * max(0, 1 - abs(u - .5) * 14)
        pts.append((x + s * (dx + tip) + J(.3), y))
    stroke(pg, pts)
def drawn_manicule(pg, x, y, w=46):  # a hand-drawn copy of the printed fist, pointing right, its fingertip at (x, y)
    h = w * MAN['h'] / MAN['w']; tipx = max(p[0] for p in MAN['pts']); tipy = [p[1] for p in MAN['pts'] if p[0] == tipx][0]
    stroke(pg, [(x - (tipx - px) * w + J(.4), y - (tipy - py) * h + J(.4)) for px, py in MAN['pts'][::2]])
def tortoise(pg, x, y, s=1.0):
    shell = [(x + 18 * s * math.cos(a), y - 11 * s * math.sin(a)) for a in [math.pi * k / 20 for k in range(21)]]
    stroke(pg, shell); stroke(pg, [(x - 18 * s, y), (x + 18 * s, y)])
    stroke(pg, [(x - 8 * s, y - 1), (x - 4 * s, y - 9 * s), (x + 4 * s, y - 9 * s), (x + 8 * s, y - 1)])  # shell plates
    stroke(pg, [(x + 18 * s, y - 2 * s), (x + 24 * s, y - 6 * s), (x + 28 * s, y - 4 * s), (x + 26 * s, y), (x + 19 * s, y)])  # head
    for lx in (-12, -4, 6, 13): stroke(pg, [(x + lx * s, y), (x + (lx - 1) * s, y + 5 * s)])
def sun(pg, x, y, r=6):
    stroke(pg, [(x + r * math.cos(2 * math.pi * k / 18) + J(.3), y + r * math.sin(2 * math.pi * k / 18) + J(.3)) for k in range(19)])
    for k in range(8):
        a = 2 * math.pi * k / 8 + .2; stroke(pg, [(x + (r + 3) * math.cos(a), y + (r + 3) * math.sin(a)), (x + (r + 8) * math.cos(a), y + (r + 8) * math.sin(a))])
def nb(pg, x, y):  # NB, as a reader's quill would write it
    stroke(pg, [(x, y + 12), (x, y), (x + 8, y + 12), (x + 8, y - 1)])
    stroke(pg, [(x + 13, y + 12), (x + 13, y - 1), (x + 19, y), (x + 20, y + 4), (x + 14, y + 6), (x + 21, y + 8), (x + 21, y + 12), (x + 13, y + 12)])
def qmark(pg, x, y):
    stroke(pg, [(x + 8 * math.cos(a), y - 12 + 8 * math.sin(a)) for a in [math.pi * (1.1 + k * .12) for k in range(14)]] + [(x + 1, y - 3), (x, y + 4), (x, y + 8)])
    stroke(pg, [(x, y + 15), (x + 1, y + 16.5)])
def bang(pg, x, y):
    stroke(pg, [(x, y - 10), (x + .5, y + 6)]); stroke(pg, [(x + .5, y + 12), (x + 1, y + 13.5)])
def select(pg, ph):
    goto(pg, ph); penoff(pg)
    pg.evaluate("()=>{const s=getSelection(); s.removeAllRanges(); s.addRange(window.__r)}"); pg.wait_for_timeout(200)
def highlight(pg, ph):
    select(pg, ph); pg.click('#hl'); pg.wait_for_timeout(150)
def note(pg, ph, text):
    select(pg, ph); pg.click('#nt'); pg.wait_for_timeout(120); pg.keyboard.type(text); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
def margin_note(pg, ph, text, dy=0):  # a free note in the right margin, below another
    r = goto(pg, ph); L, R = cols(pg); penoff(pg); pen(pg, 'note')
    pg.mouse.click(R + 20, r[0][1] + dy); pg.wait_for_timeout(120); pg.keyboard.type(text); pg.keyboard.press('Enter'); pg.wait_for_timeout(150); penoff(pg)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); ctx = b.new_context(viewport={'width': 1440, 'height': 860}); setup_fonts(ctx); pg = ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(900)
    assert pg.evaluate('document.fonts.check("16px \\"IM Fell English\\"")')

    # 1. the house full of books
    r = goto(pg, 'books are to be found in almost every room of the house'); pen(pg, 'fine'); underline(pg, r, wave=.6)
    note(pg, 'in almost every room of the house', 'whose house? not the scullery, not the servants’ attic')
    r = goto(pg, 'it is a sunny room, with windows opening on a garden'); pen(pg, 'brown'); L, R = cols(pg); sun(pg, L - 30, r[0][1] + 8)

    # 2. the question she asks and won't answer
    highlight(pg, 'What is the right way to set about it?')
    note(pg, 'What is the right way to set about it?', 'she asks, then declines to answer: that is the method')
    r = goto(pg, 'And is it pleasure, or profit'); pen(pg, 'pencil'); L, R = cols(pg); qmark(pg, R + 22, r[0][1] + 12)

    # 3. freedom, and for whom
    r = goto(pg, 'Here in this room, if nowhere else, we breathe the air of freedom.'); pen(pg, 'brown'); underline(pg, r, wave=1.1)
    r = goto(pg, 'Here simple and learned, man and woman are alike.'); pen(pg, 'pencil'); L, R = cols(pg); bracket(pg, r, 'l')
    note(pg, 'man and woman are alike', 'Really? three years later A Room of One’s Own says otherwise https://en.wikipedia.org/wiki/A_Room_of_One%27s_Own')
    margin_note(pg, 'man and woman are alike', '— or she is hoping the library can make it so', dy=58)

    # 4. the canon sneaks in
    r = goto(pg, '“Paradise Lost”'); pen(pg, 'fine'); circle(pg, r[0])
    r = goto(pg, '“Tess of the D’Urbervilles”'); circle(pg, r[0])
    note(pg, '“Paradise Lost”', 'no laws, she says, but the canon walks in anyway')

    # 5. a bestiary
    r = goto(pg, 'each differs from the other as a tiger differs from a tortoise, a tortoise from an elephant.'); pen(pg, 'fine'); L, R = cols(pg)
    tortoise(pg, R + 34, r[-1][3] + 14, .9)
    note(pg, 'as a tiger differs from a tortoise', 'a bestiary of books')
    margin_note(pg, 'as a tiger differs from a tortoise', '(I read like the tortoise)', dy=64)

    # 6. the reader as accomplice
    highlight(pg, 'Be his fellow worker, become his accomplice.')
    r = goto(pg, 'accomplice'); pen(pg, 'brown'); circle(pg, r[0])
    r = goto(pg, 'Be his fellow worker'); pen(pg, 'quill'); L, R = cols(pg); drawn_manicule(pg, L - 10, r[0][1] + 9, 44)
    note(pg, 'become his accomplice', 'judge as a fellow criminal, not from the bench')
    r = goto(pg, 'begin by writing them'); pen(pg, 'fine'); underline(pg, r, double=True); L, R = cols(pg); bang(pg, R + 16, r[0][1] + 6)
    note(pg, 'begin by writing them', 'so every reader is a writer who stopped? I’m not sure')

    # 7. the end
    r = goto(pg, 'It is by the means of such readers that masterpieces are helped into the world.'); pen(pg, 'quill'); brace(pg, r, 'r'); L, R = cols(pg); nb(pg, R + 34, (r[0][1] + r[-1][3]) / 2 - 6)
    r = goto(pg, 'It is true that we get nothing whatsoever except pleasure from reading'); pen(pg, 'brown'); underline(pg, r, wave=.8); penoff(pg)
    note(pg, 'nothing whatsoever except pleasure', 'Really? nothing?')
    r = goto(pg, 'If the moralists ask us how we can justify our love of reading'); penoff(pg); pen(pg, 'note'); L, R = cols(pg)
    pg.mouse.click(R + 20, r[0][1] + 4); pg.wait_for_timeout(120)
    pg.keyboard.type('Two defences of reading pull against each other here. One is free: no laws, no authorities, every reader equal in the library. The other is severe: read as an accomplice, then judge with the utmost severity, so that masterpieces are helped into the world. The free reader and the severe judge are not obviously the same person. Perhaps the essay’s answer is time: read freely first, judge later. Is slow reading the space between the two?')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(150); penoff(pg)
    highlight(pg, 'we have loved reading.')
    r = goto(pg, 'we have loved reading.'); pen(pg, 'quill'); L, R = cols(pg); drawn_manicule(pg, L - 10, r[0][1] + 9, 44); penoff(pg)
    note(pg, 'we have loved reading.', 'the only answer she gives, and the right one')

    m = pg.evaluate('JSON.parse(localStorage.getItem("src-woolf-1926-v1")||"[]")')
    json.dump(m, open('/home/claude/site/seed/seed.json', 'w'), separators=(',', ':'))
    print('marks', len(m), {k: sum(1 for x in m if x['pen'] == k) for k in set(x['pen'] for x in m)}, 'errors', errs)
    for i, ph in enumerate(['books are to be found', 'Here simple and learned', 'Paradise Lost', 'Be his fellow worker', 'masterpieces are helped', 'we have loved reading']):
        goto(pg, ph); pg.screenshot(path=f'/home/claude/tests/seed_{i}.png')
    b.close()
