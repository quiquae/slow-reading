import html, re
paras = [p.strip() for p in open('/home/claude/site/essay.txt').read().split('\n\n') if p.strip()]
fh = open('/home/claude/manicule/lib/freehand.js').read()
body = []
for i,p in enumerate(paras):
    t = html.escape(p, quote=False)
    if i == 0:
        # drop cap: first letter wrapped, rest of the paragraph stays one text node after it
        body.append(f'<p class="first" data-i="{i}"><span class="drop" aria-hidden="true">A</span><span class="sr">A</span>{t[1:]}</p>')
    else:
        body.append(f'<p data-i="{i}">{t}</p>')
BODY = "\n".join(body)
TEMPLATE = open('/home/claude/site/template.html').read()
import json, sys
SEED = json.dumps(json.load(open('/home/claude/site/seed/seed.json')), separators=(',',':')).replace('<','\\u003c')
LZ = open('/home/claude/manicule/lib/lz-string.min.js').read()
out = TEMPLATE.replace('%%BODY%%', BODY).replace('%%SEED%%', SEED).replace('%%LZ%%', LZ).replace('%%FREEHAND%%', fh)
open('/home/claude/site/index.html','w').write(out)
print(len(out))


# the club's front page
L = open('/home/claude/site/landing.html').read().replace('%%MANICULE%%', open('/home/claude/site/manicule_inline.svg').read().replace('class="man"', 'class="man" role="img" aria-label="A printed pointing hand"'))
open('/home/claude/site/landing.built.html', 'w').write(L)
