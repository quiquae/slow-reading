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
    print('goto', ph[:40], flush=True)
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

def trilithon(pg, x, y, s=1.0):  # Stonehenge, three stones
    stroke(pg, [(x - 12*s, y), (x - 12*s + J(.4), y - 18*s), (x - 6*s, y - 18*s), (x - 6*s + J(.4), y)])
    stroke(pg, [(x + 6*s, y), (x + 6*s + J(.4), y - 18*s), (x + 12*s, y - 18*s), (x + 12*s + J(.4), y)])
    stroke(pg, [(x - 15*s, y - 18*s), (x - 14*s, y - 23*s), (x + 15*s, y - 22*s), (x + 15*s, y - 18*s)])
    stroke(pg, [(x - 22*s, y + 1), (x + 22*s, y + J(.6))])
def cat(pg, x, y):  # a cat, sitting, seen from behind its own idea
    stroke(pg, [(x + 5*math.cos(a), y - 20 + 5*math.sin(a)) for a in [2*math.pi*k/16 for k in range(17)]])
    stroke(pg, [(x - 4, y - 23), (x - 4, y - 29), (x - 1, y - 25), (x + 1, y - 25), (x + 4, y - 29), (x + 4, y - 23)])
    stroke(pg, [(x - 3, y - 16), (x - 7, y - 8), (x - 8, y), (x + 8, y), (x + 7, y - 8), (x + 3, y - 16)])
    stroke(pg, [(x + 8, y - 1), (x + 14, y - 2), (x + 16, y - 7), (x + 13, y - 11)])
def snail(pg, x, y):
    stroke(pg, [(x + 7*(1 - k/40)*math.cos(4*math.pi*k/40), y - 8 + 7*(1 - k/40)*math.sin(4*math.pi*k/40)) for k in range(41)])
    stroke(pg, [(x - 7, y), (x + 14, y), (x + 17, y - 4), (x + 19, y - 10)]); stroke(pg, [(x + 16, y - 4), (x + 15, y - 10)])
def crocus(pg, x, y):
    stroke(pg, [(x, y), (x + J(.5), y - 18)])
    stroke(pg, [(x, y - 2), (x - 6, y - 12), (x - 7, y - 16)]); stroke(pg, [(x, y - 4), (x + 5, y - 12), (x + 7, y - 17)])
    stroke(pg, [(x - 4, y - 18), (x - 5, y - 26), (x - 1, y - 22), (x, y - 28), (x + 1, y - 22), (x + 5, y - 26), (x + 4, y - 18), (x - 4, y - 18)])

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

    L, R = cols(pg)
    # the house of books
    r = goto(pg, 'books are to be found in almost every room of the house'); pen(pg, 'fine'); underline(pg, r, wave=.6)
    note(pg, 'in almost every room of the house', 'whose house?? the servants don’t get a library')
    margin_note(pg, 'in almost every room of the house', 'people did say this at the time. Priestley reviewed the 1932 Common Reader (this essay is the last one in it) and lumped her in with “terrifically sensitive, cultured, invalidish ladies”. she wrote a furious letter back about middlebrows and never sent it. Melba Cuddy-Keane calls her a “democratic highbrow” which feels right https://www.themarginalian.org/2014/11/05/virginia-woolf-middlebrow/', dy=40)
    r = goto(pg, 'it is a sunny room, with windows opening on a garden'); pen(pg, 'brown'); sun(pg, L - 30, r[0][1] + 8)
    # the question she will not answer
    highlight(pg, 'What is the right way to set about it?')
    note(pg, 'What is the right way to set about it?', 'she never answers this. on purpose i think')
    r = goto(pg, 'And is it pleasure, or profit'); pen(pg, 'pencil'); qmark(pg, R + 22, r[0][1] + 12)
    note(pg, 'I will lay before you some of the thoughts', 'this started as a talk at Hayes Court school in Kent, 1926. so “you” was a room of pupils')
    r = goto(pg, 'Here in this room, if nowhere else, we breathe the air of freedom.'); pen(pg, 'brown'); underline(pg, r, wave=1.1)
    r = goto(pg, 'Here simple and learned, man and woman are alike.'); pen(pg, 'pencil'); bracket(pg, r, 'l')
    note(pg, 'man and woman are alike', 'really? read A Room of One’s Own (1929) https://www.columbia.edu/~em36/VirginiaWoolf/A12c%20-%20ARoomOfOnesOwn-1929-Harcourt.pdf')
    margin_note(pg, 'man and woman are alike', 'or she’s hoping the library makes it true', dy=70)
    r = goto(pg, '“Paradise Lost”'); pen(pg, 'fine'); circle(pg, r[0])
    r = goto(pg, '“Tess of the D’Urbervilles”'); circle(pg, r[0])
    note(pg, '“Paradise Lost”', 'no laws lol. then straight to Milton')
    # the bestiary
    r = goto(pg, 'each differs from the other as a tiger differs from a tortoise, a tortoise from an elephant.'); pen(pg, 'fine'); tortoise(pg, L - 44, r[-1][3] + 6, .9)
    note(pg, 'as a tiger differs from a tortoise', 'a bestiary of books!')
    r = goto(pg, 'bringing Queen Victoria to the throne six months before her time'); pen(pg, 'pencil'); underline(pg, r)
    note(pg, 'Queen Victoria to the throne', 'june 1837 if anyone’s checking')
    r = goto(pg, 'four petals'); pen(pg, 'brown'); circle(pg, r[0])
    note(pg, 'a violet has four petals', 'violets have 5. she’s teasing them')
    note(pg, 'The tortoise is bald and shiny', 'me, the tortoise')
    note(pg, 'Zoölogical Gardens', 'zoölogical!!')
    highlight(pg, 'they are always breeding new species from unexpected matches among themselves')
    note(pg, 'breeding new species', 'like the prose poem. or this club')
    # the accomplice
    highlight(pg, 'Be his fellow worker, become his accomplice.')
    r = goto(pg, 'accomplice'); pen(pg, 'brown'); circle(pg, r[0])
    r = goto(pg, 'Be his fellow worker'); pen(pg, 'quill'); drawn_manicule(pg, L - 10, r[0][1] + 9, 44)
    note(pg, 'become his accomplice', 'reader as accomplice. love this')
    r = goto(pg, 'begin by writing them'); pen(pg, 'fine'); underline(pg, r, double=True); bang(pg, R + 14, r[0][1] + 6)
    note(pg, 'begin by writing them', 'hmm. so readers are just writers who gave up? don’t agree')
    r = goto(pg, 'where he was confined by the gout'); pen(pg, 'pencil'); underline(pg, r, wave=.8)
    note(pg, 'confined by the gout', 'the gout is the best bit of Crusoe')
    note(pg, 'Matrimony as the origin of change', 'Mr Woodhouse would hate a reading club. too much change')
    # Stonehenge
    highlight(pg, 'they would not exist at all upon the top of Stonehenge')
    r = goto(pg, 'they would not exist at all upon the top of Stonehenge'); pen(pg, 'fine'); trilithon(pg, L - 40, r[-1][3] + 2, 1.0)
    note(pg, 'upon the top of Stonehenge', 'Emma at Stonehenge. someone please write it')
    note(pg, 'He can scarcely stagger through the desert of her novels.', 'Charlotte Brontë basically said this in 1848')
    # not reading
    r = goto(pg, 'is Keats a fool or am I?'); pen(pg, 'brown'); underline(pg, r, wave=.7)
    note(pg, 'is Keats a fool or am I?', 'both. most tuesdays')
    highlight(pg, 'to skip and saunter, to suspend judgment, to lounge and loaf down the alleys and bye-streets of letters')
    r = goto(pg, 'to skip and saunter'); pen(pg, 'quill'); nb(pg, L - 40, r[0][1] + 2); penoff(pg)
    note(pg, 'to skip and saunter', 'permission to skim. finally')
    note(pg, 'an adequate pension for one’s widow', 'ha')
    # the open windows
    r = goto(pg, 'The windows of the houses are open; the blinds are drawn up.'); pen(pg, 'brown'); bracket(pg, r, 'l'); penoff(pg)
    r = goto(pg, 'The windows of the houses are open'); pen(pg, 'note'); pg.mouse.click(R + 20, r[0][1] + 2); pg.wait_for_timeout(120)
    pg.keyboard.type('this is exactly what reading someone else’s margins feels like. you’re outside a lit window, you can see them laughing at the table but not what about. you only ever get half the conversation and that’s the fun of it. medieval readers did this too, little hands and faces and fights in the margins https://www.bl.uk/stories/blogs/posts/ludicrous-figures-in-the-margin')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(150); penoff(pg)
    r = goto(pg, 'a fine green parrot'); pen(pg, 'pencil'); circle(pg, r[0]); penoff(pg)
    r = goto(pg, 'A thimble, a skull, a pair of scissors, a sheaf of sonnets'); pen(pg, 'fine'); underline(pg, r, wave=.5)
    note(pg, 'A thimble, a skull', 'every archive box i’ve ever opened')
    note(pg, 'they are an inferior form of fiction', 'really?? historians will riot')
    r = goto(pg, 'as a stone destroys a bubble'); pen(pg, 'pencil'); underline(pg, r, wave=1.0)
    note(pg, 'as a stone destroys a bubble', 'lovely')
    # poetry, cats, snails
    highlight(pg, 'The sight of a crocus in a garden will suddenly bring to mind all the spring days that have ever been.')
    r = goto(pg, 'The sight of a crocus in a garden'); pen(pg, 'brown'); crocus(pg, L - 36, r[0][1] + 18)
    r = goto(pg, 'With that saying, of course, the cat is out of the bag.'); pen(pg, 'fine'); cat(pg, L - 36, r[0][1] + 16)
    r = goto(pg, 'the after reading'); pen(pg, 'brown'); circle(pg, r[0]); penoff(pg)
    r = goto(pg, 'the after reading'); pen(pg, 'note'); pg.mouse.click(R + 20, r[0][1] + 2); pg.wait_for_timeout(120)
    pg.keyboard.type('the after reading!! this is why you write in the margins. you finish, you go for a walk, pick a snail off something, and then the whole book comes back to you. if it’s in the margin the next person gets that bit too')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(150); penoff(pg)
    r = goto(pg, 'as one is picking a snail from a rose'); pen(pg, 'pencil'); snail(pg, L - 38, r[0][1] + 12); penoff(pg)
    note(pg, 'picking a snail from a rose', 'medieval knights used to fight snails in the margins. no one knows why https://www.bl.uk/stories/blogs/posts/knight-v-snail')
    note(pg, 'a castle, a cowshed, a gothic ruin', 'mostly cowsheds tbh')
    note(pg, 'crush one’s own foot into another person’s shoe', 'so don’t read the margins first?')
    margin_note(pg, 'crush one’s own foot into another person’s shoe', 'read them second', dy=40)
    note(pg, 'If we have just read “Clarissa Harlowe,”', 'clarissa is nearly a million words. that after reading takes a year')
    # the end
    r = goto(pg, 'It is by the means of such readers that masterpieces are helped into the world.'); pen(pg, 'quill'); brace(pg, r, 'r'); nb(pg, R + 34, (r[0][1] + r[-1][3]) / 2 - 6)
    r = goto(pg, 'It is true that we get nothing whatsoever except pleasure from reading'); pen(pg, 'brown'); underline(pg, r, wave=.8); penoff(pg)
    note(pg, 'nothing whatsoever except pleasure', 'really? nothing?')
    note(pg, 'grown from pigs to men and women', 'and the rabbits got scarier https://www.bl.uk/stories/blogs/posts/medieval-killer-rabbits-when-bunnies-strike-back')
    highlight(pg, 'we have loved reading.')
    r = goto(pg, 'we have loved reading.'); pen(pg, 'quill'); drawn_manicule(pg, L - 10, r[0][1] + 9, 44); penoff(pg)
    note(pg, 'we have loved reading.', 'the only answer she gives. right one though')

    m = pg.evaluate('JSON.parse(localStorage.getItem("src-woolf-1926-v1")||"[]")')
    HAND = {0: ['whose house', 'people did say', 'this started as a talk', 'really? read A Room', 'really?? historians', 'hmm. so readers'],
            1: ['no laws lol', 'june 1837', 'violets have 5', 'me, the tortoise', 'zoölogical', 'both. most', 'mostly cowsheds', 'Emma at Stonehenge', 'medieval knights', 'and the rabbits', 'she never answers'],
            2: ['a bestiary', 'like the prose poem', 'reader as accomplice', 'permission to skim', 'this is exactly what', 'the after reading', 'lovely', 'the only answer'],
            3: ['or she’s hoping', 'read them second', 'so don’t read', 'really? nothing', 'Mr Woodhouse', 'Charlotte Brontë', 'the gout', 'every archive', 'clarissa']}
    for x in m:
        if x['pen'] == 'note':
            x['hand'] = next((h for h, ks in HAND.items() if any(x['text'].startswith(k) for k in ks)), 0)
    json.dump(m, open('/home/claude/site/seed/seed.json', 'w'), separators=(',', ':'))
    print('marks', len(m), {k: sum(1 for x in m if x['pen'] == k) for k in set(x['pen'] for x in m)}, 'errors', errs)
    for i, ph in enumerate(['books are to be found', 'Here simple and learned', 'bald and shiny', 'Be his fellow worker', 'top of Stonehenge', 'skip and saunter', 'The windows of the houses', 'cat is out of the bag', 'picking a snail', 'we have loved reading']):
        goto(pg, ph); pg.screenshot(path=f'/home/claude/tests/seed_{i}.png')
    b.close()
