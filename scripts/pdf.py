import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox","--allow-file-access-from-files"])
        pg = await b.new_page()
        await pg.goto("file:///home/claude/a06/report/report.html"); await pg.wait_for_timeout(1500)
        await pg.pdf(path=sys.argv[1], format="A4", print_background=True, display_header_footer=True,
            header_template="<span></span>",
            footer_template="<div style='font-size:8pt;width:100%;text-align:center;font-family:serif'>Assignment #06 — Nurassyl Turarbek, 24B032077 — page <span class='pageNumber'></span> / <span class='totalPages'></span></div>",
            margin={"top":"18mm","bottom":"18mm","left":"18mm","right":"16mm"})
        await b.close()
asyncio.run(main())
