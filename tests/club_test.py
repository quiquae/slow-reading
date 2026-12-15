# Two readers in one club: A starts it from the front page and draws; B opens the link, sees A's mark, adds a note; A sees B's note.
from playwright.sync_api import sync_playwright
B = 'http://127.0.0.1:8790'
def draw(pg):
    pg.evaluate("(()=>{const p=document.querySelectorAll('#text p')[1]; scrollTo(0, p.getBoundingClientRect().top+scrollY-150)})()"); pg.wait_for_timeout(100)
    bx = pg.locator('#text p').nth(1).bounding_box(); pg.click('#pen'); pg.mouse.move(bx['x'] + 30, bx['y'] + 40); pg.mouse.down()
    for i in range(18): pg.mouse.move(bx['x'] + 30 + i * 8, bx['y'] + 40 + (i % 3))
    pg.mouse.up(); pg.click('#pen')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []
    a = b.new_context(viewport={'width': 1280, 'height': 900}).new_page(); a.on('pageerror', lambda e: errs.append(str(e)))
    a.goto(B + '/'); a.fill('#cname', 'the Tuesday club'); a.click('#start button'); a.wait_for_url('**/woolf/?club=*'); a.wait_for_timeout(800)
    url = a.url; print('club link', url, '| heading:', a.evaluate('document.getElementById("insc").textContent'), '| A sees seed marks:', a.evaluate('document.querySelectorAll("#marks path").length'))
    draw(a); a.wait_for_timeout(1800)
    bb = b.new_context(viewport={'width': 1280, 'height': 900}).new_page(); bb.on('pageerror', lambda e: errs.append(str(e)))
    bb.goto(url); bb.wait_for_timeout(1200)
    print('B sees A\'s marks:', bb.evaluate('document.querySelectorAll("#marks path").length'))
    bb.evaluate("(()=>{const p=document.querySelectorAll('#text p')[2]; scrollTo(0, p.getBoundingClientRect().top+scrollY-150)})()"); bb.wait_for_timeout(100)
    tb = bb.locator('#text').bounding_box(); bx = bb.locator('#text p').nth(2).bounding_box()
    bb.click('#pen'); bb.click('[data-pen=note]'); bb.mouse.click(tb['x'] + tb['width'] + 30, bx['y'] + 30); bb.wait_for_timeout(100)
    bb.keyboard.type('hello from B'); bb.keyboard.press('Enter'); bb.wait_for_timeout(1800)
    a.reload(); a.wait_for_timeout(1200)
    print('A sees B\'s note:', a.evaluate('[...document.querySelectorAll(".note")].map(n=>n.textContent)'), '| A keeps own mark:', a.evaluate('document.querySelectorAll("#marks path").length'))
    print('errors', errs); b.close()
