"""計時：開始、切換、結束、忘記結束、跨早上 6 點、修改、手塗和計時重疊、每週加總。"""
import asyncio, datetime, json, os, pathlib
from playwright.async_api import async_playwright
PAGE = (pathlib.Path(__file__).resolve().parent.parent / 'docs' / 'index.html').as_uri()
SHOT = os.environ.get('SHOT')
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None); er = []
    async def new(dt, w=390, h=800):
      c = await b.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Taipei', has_touch=w < 700)
      await c.add_init_script("delete window.PLANNER_DB;Object.defineProperty(window,'PLANNER_DB',{set(){},get(){return null}})")
      g = await c.new_page(); g.set_default_timeout(5000); g.on('pageerror', lambda e: er.append(str(e)))
      await g.clock.install(time=datetime.datetime.fromisoformat(dt)); await g.goto(PAGE + '#day'); await g.wait_for_timeout(500); return g
    async def later(g, m): await g.clock.fast_forward(m * 60000); await g.wait_for_timeout(120)
    async def shot(g, n, full=False):
      if SHOT: await g.screenshot(path=f'{SHOT}/{n}.png', full_page=full)
    async def doc(g, d):
      await g.clock.run_for(1200); return json.loads(await g.evaluate("localStorage['planner27-local']||'{}'")).get(d, {})
    ses = lambda d: sorted([v['c'], v['r'], v['a'], v['b'], v['n']] for k, v in d.items() if k.startswith('s_') and v)
    hm = lambda h, m=0: ((h * 60 + m) - 360) % 1440
    go = lambda g, c: g.click(f'[data-go={c}]')

    g = await new('2026-12-26T12:05:00+08:00'); await shot(g, 't0')
    await go(g, 'd'); await g.wait_for_timeout(80); assert '正在計時：猶豫' in await g.inner_text('.run'); await g.clock.run_for(7000); k = [await g.inner_text('[data-clk]'), await g.inner_text('#tb b')]; assert set(k) <= {'0:06', '0:07', '0:08'}, k; await shot(g, 't1a'); await g.click('[data-why=去哪裡]'); await g.clock.run_for(716000)
    assert '猶豫・去哪裡' in await g.inner_text('#tb p') and '12:0' in await g.inner_text('#tb p'); await shot(g, 't1', True)
    await go(g, 'r'); assert await g.inner_text('#undo') == '寫下決定'; await g.click('#undo'); await g.fill('#sn', '去台北車站'); await shot(g, 't2'); await g.click('#sok')
    await later(g, 35); await go(g, 't'); await later(g, 20); await g.click('#tstop')
    d = await doc(g, 'day-2026-12-26')
    assert ses(d) == [['d', '去哪裡', hm(12, 5), hm(12, 17), '去台北車站'], ['r', '', hm(12, 17), hm(12, 52), ''], ['t', '', hm(12, 52), hm(13, 12), '']], ses(d)
    # 等比例：12 點那格，12:05 起，空 5 分、猶豫 12 分、準備 13 分
    st = await g.evaluate("[...document.querySelector('[data-i=\"12\"] u').querySelectorAll('i')].map(e=>[e.dataset.c,parseFloat(e.style.left),parseFloat(e.style.width)])")
    assert [(x[0], round(x[1] * .3), round(x[2] * .3)) for x in st] == [('d', 5, 12), ('r', 17, 13)], st
    # 復原結束
    await go(g, 'e'); await later(g, 30); await g.click('#tstop'); await g.click('#undo'); assert '吃飯' in await g.inner_text('#tb p'); await g.click('#tstop')
    # 太短不記
    n = len(ses(await doc(g, 'day-2026-12-26'))); await go(g, 'b'); await g.click('#tstop'); assert len(ses(await doc(g, 'day-2026-12-26'))) == n
    # 點格子看時間、修改
    await g.click('[data-i="12"]'); t = await g.inner_text('.info'); assert '12:05–12:17' in t and '最後決定：去台北車站' in t, t; await shot(g, 't3', True)
    await g.click('[data-se] >> nth=1'); await g.fill('#sb', '12:10'); await g.click('#sok'); assert '結束要比開始晚' in await g.inner_text('#se')
    await g.fill('#sb', '12:50'); await g.click('#sok'); assert ['r', '', hm(12, 17), hm(12, 50), ''] in ses(await doc(g, 'day-2026-12-26'))
    # 補一段、刪除、復原
    await g.click('[data-i="6"]'); await g.click('[data-sn]'); await g.select_option('#sc', 'd'); await g.click('[data-r=吃什麼]'); await g.fill('#sa', '09:10'); await g.fill('#sb', '09:20'); await g.click('#sok')
    assert ['d', '吃什麼', hm(9, 10), hm(9, 20), ''] in ses(await doc(g, 'day-2026-12-26'))
    await g.click('[data-se]'); await g.click('#sdel'); assert not any(x[1] == '吃什麼' for x in ses(await doc(g, 'day-2026-12-26'))); await g.click('#undo')
    # 手塗：沒打開不會塗；打開後塗，計時的部分保留
    assert not (await doc(g, 'day-2026-12-26')).get('time'); await g.click('summary:has-text("補畫")'); await g.click('[data-brush=w]'); await g.click('[data-i="12"]')
    st = await g.evaluate("[...document.querySelector('[data-i=\"12\"] u').querySelectorAll('i')].map(e=>e.dataset.c).join('')"); assert st == 'wdr', st
    await g.evaluate("location.hash='week-0'"); await g.wait_for_timeout(150); t = await g.inner_text('main'); await shot(g, 't4')
    assert '工作 5 分' in t and '吃什麼' in t and '平均 33 分' in t, t
    await g.evaluate("location.hash='month-1'"); await g.wait_for_timeout(150)

    # 忘記結束，關掉再打開
    g = await new('2026-12-26T14:00:00+08:00'); await go(g, 'd'); await g.click('[data-why=穿什麼]'); await g.clock.run_for(1200); await later(g, 300); await g.reload(); await g.wait_for_timeout(500)
    assert '5 小時' in await g.inner_text('#sh'); await shot(g, 't5'); await g.fill('#sb', '20:00'); await g.click('#sok'); assert '還沒到' in await g.inner_text('#se')
    await g.fill('#sb', '14:25'); await g.click('#sok'); assert ses(await doc(g, 'day-2026-12-26')) == [['d', '穿什麼', hm(14), hm(14, 25), '']]; assert await g.is_hidden('#tb')
    # 還在進行：先不問
    await go(g, 'w'); await later(g, 150); await g.click('#tstop'); await g.click('#sx'); assert '2:30:' in await g.inner_text('#tb p'); await g.click('#tstop'); await g.click('#undo')

    # 閱讀：按一下開始，結束後記成一段
    g = await new('2026-12-26T20:00:00+08:00'); await go(g, 'k'); assert '正在計時：閱讀' in await g.inner_text('#now'); await g.clock.run_for(1200); await later(g, 25); await g.click('#tstop'); assert ses(await doc(g, 'day-2026-12-26')) == [['k', '', hm(20), hm(20, 25), '']], ses(await doc(g, 'day-2026-12-26'))
    # 睡過早上 6 點，分成兩天；12 小時內不會問
    g = await new('2026-12-27T01:10:00+08:00'); await go(g, 'z'); await g.clock.run_for(1200); await later(g, 440); await g.reload(); await g.wait_for_timeout(500); assert not await g.evaluate("document.querySelector('#sd').open")
    await g.click('#tstop'); assert ses(await doc(g, 'day-2026-12-26')) == [['z', '', hm(1, 10), 1440, '']]; assert ses(await doc(g, 'day-2026-12-27')) == [['z', '', 0, hm(8, 30), '']], ses(await doc(g, 'day-2026-12-27'))

    # 電腦：滑過去看時間
    g = await new('2026-12-26T09:00:00+08:00', 1100, 900)
    for c, m in (('b', 25), ('r', 50), ('t', 40), ('l', 110), ('e', 45), ('h', 95), ('w', 80), ('s', 60), ('i', 70), ('p', 35)): await go(g, c); await later(g, m)
    await go(g, 'd'); await g.click('[data-why=吃什麼]'); await later(g, 50); await go(g, 'z'); await later(g, 60)
    await g.hover('#g i[data-c=t] >> nth=0'); assert '10:15–10:55' in await g.inner_text('#tip'), await g.inner_text('#tip'); await shot(g, 't6')
    for w in (390, 320, 1100):
      await g.set_viewport_size({'width': w, 'height': 850})
      for h in ('day-2026-12-26', 'write-2026-12-26-1', 'week-0', 'month-1'):
        await g.evaluate(f"location.hash='{h}'"); await g.wait_for_timeout(120); assert await g.evaluate('document.documentElement.scrollWidth<=innerWidth'), (w, h)
    await g.set_viewport_size({'width': 390, 'height': 850}); await g.evaluate("location.hash='day-2026-12-26'"); await g.wait_for_timeout(150); await shot(g, 't7', True)
    assert not er, er; print('OK')
asyncio.run(main())
