from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1280,'height':900},device_scale_factor=2)
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://127.0.0.1:8790/woolf/'); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
    pg.evaluate("(()=>{const p=document.querySelectorAll('#text p')[1]; scrollTo(0, p.getBoundingClientRect().top+scrollY-150)})()"); pg.wait_for_timeout(100); box=pg.locator('#text p').nth(1).bounding_box(); tb=pg.locator('#text').bounding_box()
    # pen > note > click margin > type > click a word in the text > keep typing > Enter
    pg.click('#pen'); pg.click('[data-pen=note]')
    pg.mouse.click(tb['x']+tb['width']+30, box['y']+40); pg.wait_for_timeout(100)
    print('after margin click', pg.evaluate('[...document.querySelectorAll(".notein")].length'))
    pg.keyboard.type('Woolf on freedom')
    print('typed', pg.evaluate('[...document.querySelectorAll(".notein")].map(t=>t.value)'), pg.evaluate('document.activeElement.tagName'))
    pg.mouse.click(box['x']+300, box['y']+50); pg.wait_for_timeout(150)
    still=pg.evaluate('!!document.querySelector(".notein")'); print('ta value', pg.evaluate('[...document.querySelectorAll(".notein")].map(t=>t.value)'), 'marks so far', pg.evaluate('localStorage.getItem("src-woolf-1926-v1")'))
    pg.keyboard.type(' in reading'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    m=pg.evaluate('JSON.parse(localStorage.getItem("src-woolf-1926-v1")||"[]")'); print('notein',pg.evaluate('!!document.querySelector(".notein")'))
    print('editor stayed open after text click',still,'note',[ (x.get('text'),bool(x.get('ref'))) for x in m],'refs drawn',pg.evaluate('document.querySelectorAll(".capref").length'),'errors',errs)
    pg.screenshot(path='cap.png', clip={'x':box['x']-80,'y':box['y']-10,'width':tb['width']+330,'height':120})
    b.close()
