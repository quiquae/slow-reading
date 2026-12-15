import sys; sys.path.insert(0,'/home/claude/site/film')
from fonts_route import setup_fonts
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); ctx=b.new_context(viewport={'width':1280,'height':900}); setup_fonts(ctx); pg=ctx.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://127.0.0.1:8790/woolf/'); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(900)
    pg.evaluate('dispatchEvent(new Event("beforeprint"))'); pg.emulate_media(media='print'); pg.wait_for_timeout(200)
    pg.pdf(path='/home/claude/tests/print.pdf', format='A4', prefer_css_page_size=True, print_background=True)
    pg.emulate_media(media='screen'); pg.evaluate('dispatchEvent(new Event("afterprint"))')
    print('errors',errs, 'back to desk', not pg.evaluate('document.documentElement.classList.contains("printing")'))
    b.close()
