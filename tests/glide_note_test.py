from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1280,'height':900})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://127.0.0.1:8790/woolf/'); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(500)
    pg.evaluate("(()=>{const p=document.querySelectorAll('#text p')[1]; scrollTo(0, p.getBoundingClientRect().top+scrollY-150)})()"); pg.wait_for_timeout(100); box=pg.locator('#text p').nth(1).bounding_box()
    # glide: hold space, move without clicking
    pg.mouse.move(box['x']+40, box['y']+20); pg.keyboard.down('Space')
    for i in range(1,25): pg.mouse.move(box['x']+40+i*8, box['y']+20+(i%5)*2)
    pg.keyboard.up('Space'); pg.wait_for_timeout(200)
    n1=pg.evaluate('document.querySelectorAll("#ink g path, #ink path").length')
    # note: take up pen, choose ¶, tap the right margin, write
    pg.click('#pen'); pg.click('[data-pen=note]')
    tb=pg.locator('#text').bounding_box()
    pg.mouse.click(tb['x']+tb['width']+30, box['y']+30); pg.wait_for_timeout(100)
    pg.keyboard.type('cf. Montaigne, on reading'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    notes=pg.evaluate('[...document.querySelectorAll(".note")].map(n=>n.lastChild.textContent)')
    pg.reload(); pg.wait_for_timeout(500)
    after=pg.evaluate('[document.querySelectorAll(".note").length, JSON.parse(localStorage.getItem("src-woolf-1926-v1")||"[]").length]')
    pg.screenshot(path='/home/claude/tests/glide_note.png', clip={'x':box['x']-60,'y':box['y']-40,'width':tb['width']+260,'height':200})
    print('glide paths',n1,'notes',notes,'after reload [notes, marks]',after,'errors',errs)
    b.close()
