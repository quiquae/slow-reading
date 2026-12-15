# Builds the demo's first readers' marks as data: underlines, rings and washes follow the words (so they survive any
# line length), doodles sit in the margin measured from the text's edge, notes sit in the margin in four readers' hands.
# Made by Claude for the demo; replace with real readers' marks before launch (the club is AI-free).
import json, math, random
random.seed(11)
paras = [p.strip() for p in open('/home/claude/site/essay.txt').read().split('\n\n') if p.strip()]
texts = ['AA' + paras[0][1:]] + paras[1:]  # the first paragraph's text carries the drop cap twice (drop + screen-reader copy)
MAN = json.load(open('/home/claude/site/seed/manicule_outline.json'))
marks, T = [], [1765800000000]
def t():
    T[0] += 1000; return T[0]
def find(ph):
    for i, s in enumerate(texts):
        j = s.find(ph)
        if j >= 0: return i, j, j + len(ph)
    raise SystemExit('not found: ' + ph)
J = lambda a: random.uniform(-a, a)

def rng(ph, style, pen, sub=None):
    p, c0, c1 = find(ph)
    if sub:
        k = texts[p].find(sub, c0); c0, c1 = k, k + len(sub)
    marks.append({'fs': 20, 'p': p, 'c': c0, 'kind': 'range', 'style': style, 'pen': pen, 'c0': c0, 'c1': c1, 't': t()})
def wash(ph):
    rng(ph, 'wash', 'highlight')
    p, c0, _ = find(ph)
    marks.append({'fs': 20, 'p': p, 'c': c0, 'edge': 'l', 'ex': -24, 'pen': 'paraph', 'hand': random.choice([0, 1, 2, 3]), 't': t(), 'pts': [[0, 0]]})
def note(ph, text, hand, dy=0, ref=True, side='r'):
    p, c0, _ = find(ph)
    marks.append({'fs': 20, 'p': p, 'c': c0, 'edge': side, 'ex': 20 if side == 'r' else -210, 'pen': 'note', 'hand': hand, 'text': text,
                  'ref': {'p': p, 'c': c0} if ref else None, 'rot': round(J(1), 1), 't': t(), 'pts': [[0, dy]]})
def stroke(ph, pen, side, pts):  # pts relative to the text's edge (x) and the phrase's line top (y)
    p, c0, _ = find(ph)
    marks.append({'fs': 20, 'p': p, 'c': c0, 'se': side, 'pen': pen, 'pr': False, 't': t(), 'pts': [[round(x, 1), round(y, 1), .5] for x, y in pts]})

# doodles, drawn around (0, 0); x measured out from the text's edge
def sun(cx, cy, r=6):
    out = [[(cx + r * math.cos(2 * math.pi * k / 18) + J(.3), cy + r * math.sin(2 * math.pi * k / 18) + J(.3)) for k in range(19)]]
    for k in range(8):
        a = 2 * math.pi * k / 8 + .2; out.append([(cx + (r + 3) * math.cos(a), cy + (r + 3) * math.sin(a)), (cx + (r + 8) * math.cos(a), cy + (r + 8) * math.sin(a))])
    return out
def tortoise(x, y, s=.9):
    out = [[(x + 18 * s * math.cos(a), y - 11 * s * math.sin(a)) for a in [math.pi * k / 20 for k in range(21)]], [(x - 18 * s, y), (x + 18 * s, y)],
           [(x - 8 * s, y - 1), (x - 4 * s, y - 9 * s), (x + 4 * s, y - 9 * s), (x + 8 * s, y - 1)],
           [(x + 18 * s, y - 2 * s), (x + 24 * s, y - 6 * s), (x + 28 * s, y - 4 * s), (x + 26 * s, y), (x + 19 * s, y)]]
    for lx in (-12, -4, 6, 13): out.append([(x + lx * s, y), (x + (lx - 1) * s, y + 5 * s)])
    return out
def trilithon(x, y, s=1.1):
    return [[(x - 12*s, y), (x - 12*s + J(.4), y - 18*s), (x - 6*s, y - 18*s), (x - 6*s + J(.4), y)],
            [(x + 6*s, y), (x + 6*s + J(.4), y - 18*s), (x + 12*s, y - 18*s), (x + 12*s + J(.4), y)],
            [(x - 15*s, y - 18*s), (x - 14*s, y - 23*s), (x + 15*s, y - 22*s), (x + 15*s, y - 18*s)], [(x - 22*s, y + 1), (x + 22*s, y + J(.6))]]
def cat(x, y):
    return [[(x + 6*math.cos(a), y - 22 + 6*math.sin(a)) for a in [2*math.pi*k/16 for k in range(17)]],
            [(x - 5, y - 25), (x - 5, y - 32), (x - 1, y - 27), (x + 1, y - 27), (x + 5, y - 32), (x + 5, y - 25)],
            [(x - 3, y - 17), (x - 8, y - 9), (x - 9, y), (x + 9, y), (x + 8, y - 9), (x + 3, y - 17)],
            [(x + 9, y - 1), (x + 16, y - 2), (x + 18, y - 8), (x + 14, y - 12)]]
def snail(x, y):
    return [[(x + 8*(1 - k/40)*math.cos(4*math.pi*k/40), y - 9 + 8*(1 - k/40)*math.sin(4*math.pi*k/40)) for k in range(41)],
            [(x - 8, y), (x + 15, y), (x + 18, y - 4), (x + 20, y - 11)], [(x + 17, y - 4), (x + 16, y - 11)]]
def crocus(x, y):
    return [[(x, y), (x + J(.5), y - 18)], [(x, y - 2), (x - 6, y - 12), (x - 7, y - 16)], [(x, y - 4), (x + 5, y - 12), (x + 7, y - 17)],
            [(x - 4, y - 18), (x - 5, y - 26), (x - 1, y - 22), (x, y - 28), (x + 1, y - 22), (x + 5, y - 26), (x + 4, y - 18), (x - 4, y - 18)]]
def manicule(tipx, tipy, w=44):  # pointing right, fingertip at (tipx, tipy)
    h = w * MAN['h'] / MAN['w']; tx = max(q[0] for q in MAN['pts']); ty = [q[1] for q in MAN['pts'] if q[0] == tx][0]
    return [[(tipx - (tx - px) * w + J(.3), tipy - (ty - py) * h + J(.3)) for px, py in MAN['pts'][::2]]]
def qmark(x, y):
    return [[(x + 7 * math.cos(a), y + 2 + 7 * math.sin(a)) for a in [math.pi * (1.1 + k * .12) for k in range(14)]] + [(x + 1, y + 10), (x, y + 15), (x, y + 18)], [(x, y + 24), (x + 1, y + 25.5)]]
def bang(x, y):
    return [[(x, y), (x + .5, y + 15)], [(x + .5, y + 21), (x + 1, y + 22.5)]]
def nb(x, y):
    return [[(x, y + 12), (x, y), (x + 8, y + 12), (x + 8, y - 1)], [(x + 13, y + 12), (x + 13, y - 1), (x + 19, y), (x + 20, y + 4), (x + 14, y + 6), (x + 21, y + 8), (x + 21, y + 12), (x + 13, y + 12)]]
def bracket(x, h, side):  # spans h px from the phrase's line top
    d = 6 if side == 'l' else -6
    return [[(x + d, -1), (x, 2)] + [(x + J(.5), 2 + (h - 4) * k / 14) for k in range(15)] + [(x + d, h + 1)]]
def brace(x, h):
    pts = []
    for k in range(41):
        u = k / 40; tip = 9 * max(0, 1 - abs(u - .5) * 14); dx = 6 * (math.sin(math.pi * u) ** .15) if 0 < u < 1 else 0
        pts.append((x + dx + tip + J(.3), h * u))
    return [pts]
def put(ph, pen, side, shapes):
    for s in shapes: stroke(ph, pen, side, s)

LH = 31  # one line of the essay, in px at the demo's type size
# Readers' hands: 0 the critic, 1 the joker, 2 the romantic, 3 the replier
# the house
rng('books are to be found in almost every room of the house', 'wave', 'fine')
note('in almost every room of the house', 'whose house?? the servants don’t get a library', 0)
note('in almost every room of the house', 'people did say this at the time. Priestley reviewed the 1932 Common Reader (this essay is the last one in it) and lumped her in with “terrifically sensitive, cultured, invalidish ladies”. she wrote a furious letter back about middlebrows and never sent it. Melba Cuddy-Keane calls her a “democratic highbrow” which feels right https://www.themarginalian.org/2014/11/05/virginia-woolf-middlebrow/', 3, dy=40, ref=False)
put('it is a sunny room', 'brown', 'l', sun(-38, 12, 8))
# the question
wash('What is the right way to set about it?')
note('What is the right way to set about it?', 'she never answers this. on purpose i think', 1)
note('I will lay before you some of the thoughts', 'this started as a talk at Hayes Court school in Kent, 1926. so “you” was a room of pupils', 0)
put('And is it pleasure, or profit', 'pencil', 'l', qmark(-30, -2))
rng('Here in this room, if nowhere else, we breathe the air of freedom.', 'wave', 'brown')
p_ = find('Here simple and learned, man and woman are alike.')
put('Here simple and learned, man and woman are alike.', 'pencil', 'l', bracket(-16, LH * 2 - 6, 'l'))
note('man and woman are alike', 'really? read A Room of One’s Own (1929) https://www.columbia.edu/~em36/VirginiaWoolf/A12c%20-%20ARoomOfOnesOwn-1929-Harcourt.pdf', 0)
note('man and woman are alike', 'or she’s hoping the library makes it true', 3, dy=70, ref=False)
rng('“Paradise Lost”', 'ring', 'fine'); rng('“Tess of the D’Urbervilles”', 'ring', 'fine')
note('“Paradise Lost”', 'no laws lol. then straight to Milton', 1)
# the bestiary
put('a tortoise from an elephant', 'fine', 'l', tortoise(-56, 10, 1.3))
note('as a tiger differs from a tortoise', 'a bestiary of books!', 2)
rng('bringing Queen Victoria to the throne six months before her time', 'line', 'pencil')
note('Queen Victoria to the throne', 'june 1837 if anyone’s checking', 1)
rng('four petals', 'ring', 'brown')
note('a violet has four petals', 'violets have 5. she’s teasing them', 1)
note('The tortoise is bald and shiny', 'me, the tortoise', 1)
note('Zoölogical Gardens', 'zoölogical!!', 1)
wash('they are always breeding new species from unexpected matches among themselves')
note('breeding new species', 'like the prose poem. or this club', 2)
# the accomplice
wash('Be his fellow worker, become his accomplice.')
rng('accomplice', 'ring', 'brown')
put('Be his fellow worker', 'quill', 'l', manicule(-10, 11))
note('become his accomplice', 'reader as accomplice. love this', 2)
rng('begin by writing them', 'double', 'fine')
put('begin by writing them', 'fine', 'l', bang(-24, 4))
note('begin by writing them', 'hmm. so readers are just writers who gave up? don’t agree', 0)
rng('where he was confined by the gout', 'wave', 'pencil')
note('confined by the gout', 'the gout is the best bit of Crusoe', 3)
note('Matrimony as the origin of change', 'Mr Woodhouse would hate a reading club. too much change', 3)
wash('they would not exist at all upon the top of Stonehenge')
put('upon the top of Stonehenge', 'fine', 'l', trilithon(-56, 26, 1.5))
note('upon the top of Stonehenge', 'Emma at Stonehenge. someone please write it', 1)
note('He can scarcely stagger through the desert of her novels.', 'Charlotte Brontë basically said this in 1848', 3)
# not reading
rng('is Keats a fool or am I?', 'wave', 'brown')
note('is Keats a fool or am I?', 'both. most tuesdays', 1)
wash('to skip and saunter, to suspend judgment, to lounge and loaf down the alleys and bye-streets of letters')
put('to skip and saunter', 'quill', 'l', nb(-44, 4))
note('to skip and saunter', 'permission to skim. finally', 2)
note('an adequate pension for one’s widow', 'ha', 1)
# the windows
put('The windows of the houses are open', 'brown', 'l', bracket(-16, LH * 3 - 6, 'l'))
note('The windows of the houses are open', 'this is exactly what reading someone else’s margins feels like. you’re outside a lit window, you can see them laughing at the table but not what about. you only ever get half the conversation and that’s the fun of it. medieval readers did this too, little hands and faces and fights in the margins https://www.bl.uk/stories/blogs/posts/ludicrous-figures-in-the-margin', 2, ref=False)
rng('a fine green parrot', 'ring', 'pencil')
rng('A thimble, a skull, a pair of scissors, a sheaf of sonnets', 'wave', 'fine')
note('A thimble, a skull', 'every archive box i’ve ever opened', 3)
note('they are an inferior form of fiction', 'really?? historians will riot', 0)
rng('as a stone destroys a bubble', 'wave', 'pencil')
note('as a stone destroys a bubble', 'lovely', 2)
# poetry, cats, snails
wash('The sight of a crocus in a garden will suddenly bring to mind all the spring days that have ever been.')
put('The sight of a crocus in a garden', 'brown', 'l', crocus(-36, 26))
put('the cat is out of the bag', 'fine', 'l', cat(-38, 26))
rng('the after reading', 'ring', 'brown')
note('the after reading', 'the after reading!! this is why you write in the margins. you finish, you go for a walk, pick a snail off something, and then the whole book comes back to you. if it’s in the margin the next person gets that bit too', 2)
put('as one is picking a snail from a rose', 'pencil', 'l', snail(-42, 14))
note('picking a snail from a rose', 'medieval knights used to fight snails in the margins. no one knows why https://www.bl.uk/stories/blogs/posts/knight-v-snail', 1)
note('a castle, a cowshed, a gothic ruin', 'mostly cowsheds tbh', 1)
note('crush one’s own foot into another person’s shoe', 'so don’t read the margins first?', 3)
note('crush one’s own foot into another person’s shoe', 'read them second', 2, dy=40, ref=False)
note('If we have just read “Clarissa Harlowe,”', 'clarissa is nearly a million words. that after reading takes a year', 3)
# the end
put('It is by the means of such readers', 'quill', 'r', brace(12, LH * 2 - 4) + nb(34, LH - 10))
rng('It is true that we get nothing whatsoever except pleasure from reading', 'wave', 'brown')
note('nothing whatsoever except pleasure', 'really? nothing?', 3)
note('grown from pigs to men and women', 'and the rabbits got scarier https://www.bl.uk/stories/blogs/posts/medieval-killer-rabbits-when-bunnies-strike-back', 1)
wash('we have loved reading.')
put('we have loved reading.', 'quill', 'l', manicule(-10, 11))
note('we have loved reading.', 'YES', 2)
# more underlinings and highlights on good sentences
rng('As casually, as persistently, books have been coming together on the shelves.', 'line', 'pencil')
rng('From different books we must ask different qualities.', 'double', 'fine')
rng('they are always overflowing their boundaries', 'line', 'brown')
wash('To read a book well, one should read it as if one were writing it.')
rng('It is character that interests her.', 'line', 'fine')
wash('as he is seen by the marvellous eye of that invisible lady Jane Austen herself.')
rng('there are at least two sides to the human soul', 'wave', 'brown')
rng('He is cumbrous, involved, metaphorical.', 'line', 'pencil')
rng('They bend us and break us.', 'double', 'brown')
wash('Sometimes this natural antagonism is too great to be overcome, but trial is always worth making.')
rng('Suddenly the book becomes dull as ditchwater and heavy as lead.', 'line', 'fine')
rng('One is after rest, and fun, and oddity', 'wave', 'pencil')
rng('a coherency in it, could one but seize it.', 'line', 'brown')
rng('Metaphors are then more expressive than plain statements.', 'line', 'fine')
wash('For the humblest among us is endowed with the power of comparison.')
rng('New impressions are always completing or cancelling the old.', 'wave', 'fine')
rng('The book takes on a definite shape', 'double', 'brown')
rng('They ramify infinitely', 'line', 'pencil')
wash('It is when we can best defend our own opinions that we get most from theirs.')
rng('a good reader will give the writer the benefit of every doubt', 'line', 'fine')
wash('He will be adventurous, broad in his choice, true to his own instincts, yet ready to consider those of other people.')
rng('But that pleasure—mysterious, unknown, useless as it is—is enough.', 'double', 'brown')
for m in marks:
    if m.get('ref') is None: m.pop('ref', None)
json.dump(marks, open('/home/claude/site/seed/seed.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print(len(marks), 'marks')
