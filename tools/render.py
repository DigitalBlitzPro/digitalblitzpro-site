import sys, asyncio
from playwright.async_api import async_playwright
async def main(pairs):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width":1200,"height":800}, device_scale_factor=2)
        for src,out in pairs:
            await pg.goto("file://"+src); await pg.wait_for_load_state("networkidle")
            await pg.evaluate("document.fonts.ready")
            await pg.screenshot(path=out, full_page=True)
        await b.close()
args=sys.argv[1:]; asyncio.run(main(list(zip(args[::2],args[1::2]))))
