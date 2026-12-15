from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1280,'height':900})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://127.0.0.1:8790/woolf/'); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
    pg.evaluate("(()=>{const p=document.querySelectorAll('#text p')[1]; scrollTo(0, p.getBoundingClientRect().top+scrollY-150)})()"); pg.wait_for_timeout(100); box=pg.locator('#text p').nth(1).bounding_box()
    pg.mouse.move(box['x']+20,box['y']+12); pg.mouse.down(); pg.mouse.move(box['x']+220,box['y']+12,steps=8); pg.mouse.up(); pg.wait_for_timeout(150)
    vis=pg.evaluate('[!document.getElementById("hl").hidden,!document.getElementById("nt").hidden]')
    pg.click('#nt'); pg.wait_for_timeout(100); pg.keyboard.type('the question itself'); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    note=pg.evaluate('[...document.querySelectorAll(".note")].map(n=>[n.textContent, Math.round(n.getBoundingClientRect().left)])')
    tr=pg.evaluate('Math.round(document.getElementById("text").getBoundingClientRect().right)')
    pg.focus('#pen'); pg.keyboard.press('Space'); pg.wait_for_timeout(100)
    print('buttons shown',vis,'note',note,'text right edge',tr,'space on pen opens inks',pg.evaluate('!document.getElementById("inks").hidden'),'errors',errs)
    b.close()
