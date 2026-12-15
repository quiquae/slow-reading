import sys; sys.path.insert(0,'/home/claude/site/film')
from fonts_route import setup_fonts
from playwright.sync_api import sync_playwright
PH=['books are to be found','Here simple and learned','bald and shiny','Be his fellow worker','we have loved reading']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for w in (1440, 820, 390):
        ctx=b.new_context(viewport={'width':w,'height':860}); setup_fonts(ctx); pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('http://127.0.0.1:8790/woolf/'); pg.wait_for_timeout(900)
        for i,ph in enumerate(PH):
            pg.evaluate("""(ph)=>{for(const p of document.querySelectorAll('#text p')){if(p.textContent.includes(ph)){const r=p.getBoundingClientRect(); const i=p.textContent.indexOf(ph); scrollTo(0, scrollY + r.top + (i/p.textContent.length)*r.height - 330); return}}}""", ph)
            pg.wait_for_timeout(120); pg.screenshot(path=f'/home/claude/tests/w{w}_{i}.png')
        print(w, 'paths', pg.evaluate('document.querySelectorAll("#marks path").length'), 'notes', pg.evaluate('document.querySelectorAll(".note,.slip").length'), 'text width', pg.evaluate('Math.round(document.getElementById("text").getBoundingClientRect().width)'), errs)
        ctx.close()
    b.close()
