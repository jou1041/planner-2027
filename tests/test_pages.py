"""GitHub Pages 版：沒有 Claude 時，內容存在瀏覽器裡，搬家檔可以帶走。"""
import asyncio, functools, http.server, json, os, pathlib, threading
from playwright.async_api import async_playwright
R = pathlib.Path(__file__).resolve().parent.parent
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R / 'docs')))
threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{srv.server_port}/'
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None); er = []; bad = []
    async def new():
      g = await (await b.new_context(viewport={'width': 390, 'height': 800})).new_page(); g.on('pageerror', lambda e: er.append(str(e)))
      g.on('response', lambda r: bad.append(r.url) if r.status >= 400 and U in r.url else None); await g.goto(U); await g.wait_for_timeout(500); return g
    g = await new(); await g.goto(U + '#day-2027-02-03'); await g.wait_for_timeout(200)
    await g.fill('textarea[data-k=gain]', '會留下來'); await g.click('[data-i="4"]'); await g.wait_for_timeout(1200)
    assert await g.inner_text('#st') in ('', '已儲存')
    await g.reload(); await g.wait_for_timeout(400); assert await g.input_value('textarea[data-k=gain]') == '會留下來'
    await g.goto(U + '#search'); await g.wait_for_timeout(200)
    async with g.expect_download() as d: await g.click('#mvout')
    f = '/tmp/planner2027.json'; await (await d.value).save_as(f); print(open(f).read())
    await g.screenshot(path='/tmp/pages.png', full_page=True)
    h = await new(); await h.goto(U + '#day-2027-02-03'); await h.wait_for_timeout(200); await h.fill('textarea[data-k=diary]', '原本'); await h.goto(U + '#search'); await h.wait_for_timeout(200)
    o = json.load(open(f)); o['docs']['day-2027-02-03']['diary'] = '不該蓋掉'; o['docs']['bad"id'] = {'x': '1'}; json.dump(o, open(f, 'w'))
    await h.set_input_files('#mvin', f); await h.wait_for_timeout(1200); print(await h.inner_text('#toast')); await h.reload(); await h.goto(U + '#day-2027-02-03'); await h.wait_for_timeout(400)
    assert await h.input_value('textarea[data-k=gain]') == '會留下來' and await h.input_value('textarea[data-k=diary]') == '原本'
    assert 'bad' not in await h.evaluate("localStorage['planner27-local']")
    assert await h.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not er and not bad, (er, bad); print('OK')
asyncio.run(main())
