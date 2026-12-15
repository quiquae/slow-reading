import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width":1280,"height":900}); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: print("console", m.text))
        await pg.goto("http://127.0.0.1:8790/woolf/"); await pg.wait_for_timeout(500)
        # select a phrase in paragraph 2 by dragging
        para = pg.locator("#text p").nth(1); await para.evaluate("e=>e.scrollIntoView({block:'center'})"); await pg.wait_for_timeout(200)
        bb = await para.bounding_box()
        await pg.mouse.move(bb["x"]+120, bb["y"]+12); await pg.mouse.down(); await pg.mouse.move(bb["x"]+420, bb["y"]+12, steps=8); await pg.mouse.up()
        await pg.wait_for_timeout(300)
        vis = await pg.evaluate("[!document.getElementById('hl').hidden, String(getSelection()).length]")
        print("dbg", vis, errs)
        print("after manual", await pg.evaluate("""async()=>{document.dispatchEvent(new Event('selectionchange'));await new Promise(r=>setTimeout(r,50));const s=getSelection();const r=s.getRangeAt(0);return [document.getElementById('hl').hidden, r.commonAncestorContainer.nodeName, document.getElementById('text').contains(r.commonAncestorContainer), [...r.getClientRects()].length]}"""))
        print(await pg.evaluate("[document.getElementById('hl').hidden, getComputedStyle(document.getElementById('hl')).display, document.getElementById('hl').style.left]"))
        await pg.click("#hl", timeout=3000); await pg.wait_for_timeout(600)
        n = await pg.evaluate("document.querySelectorAll('#marks path').length")
        await pg.click("#pen"); await pg.wait_for_timeout(300)
        await pg.screenshot(path="/home/claude/tests/hl.png", clip={"x":180,"y":int(bb["y"])-170,"width":900,"height":300})
        await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(200)
        await pg.screenshot(path="/home/claude/tests/top.png", clip={"x":200,"y":160,"width":420,"height":140}, scale="device")
        print("hl button shown", vis, "marks", n, errs)
        await b.close()
asyncio.run(main())
