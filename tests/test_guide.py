"""前導：第一次打開、跳過、一路寫到這一季、AI 回覆分格、提醒、每一層看得到上一層。"""
import asyncio, datetime, json, os, pathlib
from playwright.async_api import async_playwright
PAGE = (pathlib.Path(__file__).resolve().parent.parent / 'docs' / 'index.html').as_uri(); SHOT = os.environ.get('SHOT')
REPLY = '''好的，根據我們聊的內容：

**平常會做**：開會前先寫好議程
今年: 主持 12 次會議
- **這一季**（1–3 月）：
主持 3 次會議，每次都有議程
4. 怎麼算完成：三份議程都留著

加油！'''
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None); er = []
    async def new(dt='2026-12-26T14:00:00+08:00', w=390, ai=False):
      c = await b.new_context(viewport={'width': w, 'height': 800}, timezone_id='Asia/Taipei', has_touch=w < 700, permissions=['clipboard-read', 'clipboard-write'])
      await c.add_init_script("Object.defineProperty(window,'PLANNER_DB',{set(){},get(){return null}})")
      g = await c.new_page(); g.set_default_timeout(5000); g.on('pageerror', lambda e: er.append(str(e)))
      await g.clock.install(time=datetime.datetime.fromisoformat(dt)); await g.goto(PAGE); await g.wait_for_timeout(500); return g
    async def db(g): await g.clock.run_for(1200); return json.loads(await g.evaluate("localStorage['planner27-local']||'{}'"))
    async def shot(g, n):
      assert await g.evaluate('document.documentElement.scrollWidth<=innerWidth'), n
      if SHOT: await g.screenshot(path=f'{SHOT}/{n}.png', full_page=True)
    go = lambda g, h: g.evaluate(f"location.hash='{h}'")
    nxt = lambda g: g.click('.step2 .pri')
    # 跳過：直接到今天，之後不再出現
    g = await new(); assert await g.evaluate('location.hash') == '#start-1'; await shot(g, 'g1'); await g.click('text=先跳過，直接寫今天'); await g.wait_for_timeout(150); assert '我現在在做' in await g.inner_text('main')
    assert (await db(g))['vision']['intro'] == 'seen'; await g.goto('about:blank'); await g.goto(PAGE); await g.wait_for_timeout(400); assert '我現在在做' in await g.inner_text('main')
    # 寫滿 3 天提醒一次，按掉就不再問
    for d in (26, 27, 28): await go(g, f'day-2026-12-{d}'); await g.wait_for_timeout(80); await g.fill('textarea[data-k=gain]', 'x')
    await go(g, 'day-2026-12-26'); await g.wait_for_timeout(100); assert '寫了三天' in await g.inner_text('.nx'); await shot(g, 'g9'); await g.click('[data-mute]'); assert not await g.locator('.nx').count()
    # 看清楚：點特質、自己加、欣賞的人、超過六個
    g = await new(); await g.click('text=開始'); await g.wait_for_timeout(100)
    for x in ('有智慧', '有表達力', '有品味'): await g.click(f'[data-tr={x}]')
    await g.click('[data-rmd] >> nth=0'); assert await g.locator('[data-rmd]').count() == 2; await g.click('[data-tr=有智慧]')
    await g.fill('#adp', '說話溫和'); await g.keyboard.press('Enter'); await g.click('summary:has-text("選不出來")'); await g.fill('#ada', '很冷靜'); await g.click('[data-addf]:has(#ada) button'); await shot(g, 'h2'); assert await g.locator('[data-rmd]').count() == 5
    await nxt(g); await g.wait_for_timeout(100); assert await g.locator('.card h2').inner_text() == '有智慧' and not await g.locator('main textarea').count(); await shot(g, 'h3')
    assert await g.inner_text('.step2 .pri') == '先跳過'; await g.click('.mo button >> nth=1'); await shot(g, 'h3b'); assert await g.inner_text('.step2 .pri') == '下一個' and await g.input_value('#vision_v0') == '說得出自己的看法，也說得出為什麼'
    await g.click('.mo button >> nth=2'); assert (await g.input_value('#vision_v0')).count('；') == 1; await g.click('.mo button >> nth=2'); await nxt(g); assert await g.locator('.card h2').inner_text() == '有表達力'; await nxt(g); await g.click('[data-own]'); assert await g.inner_text('#nx') == '先跳過'
    await g.locator('#vision_v2').press_sequentially('說得'); assert await g.inner_text('#nx') == '下一個' and await g.locator('.dots .did').count() == 2 and await g.evaluate("document.activeElement.id") == 'vision_v2'
    await g.fill('#vision_v2', '  '); assert await g.inner_text('#nx') == '先跳過'; await g.fill('#vision_v2', '說得出電影好在哪裡'); await shot(g, 'h3d'); await nxt(g)
    assert await g.locator('.card h2').inner_text() == '說話溫和' and not await g.locator('#enough').is_visible(); await g.fill('#vision_v3', '不急著回嘴'); assert '3 個' in await g.inner_text('#enough'); await g.click('[data-ti="1"]'); assert '夠用了' in await g.inner_text('.card'); await g.click('[data-ti="4"]'); await shot(g, 'h3c')
    await nxt(g); await g.wait_for_timeout(100); await g.fill('#vision_wed', '睡飽、吃完早餐去上班，做喜歡的工作，回家有寵物，練唱歌'); await g.wait_for_timeout(50); assert await g.locator('.in button').count() == 0 and await g.locator('.in textarea, .in input').count() == 1; await shot(g, 'h4')
    # 想練的事，在「挑今年」那頁自己加
    await go(g, 'start-6'); await g.wait_for_timeout(100); await g.fill('#adl', '做喜歡的工作'); await g.click('.addf button'); await g.fill('#adl', '練唱歌'); await g.keyboard.press('Enter'); assert await g.locator('[data-sta]').count() == 7; await shot(g, 'h6a'); await go(g, 'start-4'); await g.wait_for_timeout(100)
    v = (await db(g))['vision']; assert not v.get('later') and v['n6'] == '練唱歌' and v['at'] == 6, v
    # 停下來，下次從停下的地方繼續
    await g.click('text=今天先到這裡'); await g.wait_for_timeout(100); assert '接著想你的願景' in await g.inner_text('.nx'); await g.click('.nx a'); await g.wait_for_timeout(100); assert await g.evaluate('location.hash') == '#start-6'
    # 看清楚寫完：從目標頁點進來，直接到還沒寫的「今年先往哪裡走」；點上面的「看清楚」可以回頭改，不會洗掉進度
    await go(g, 'vision'); await g.wait_for_timeout(80); assert await g.locator('a:has-text("接著寫：今年先往哪裡走")').count() == 1; await shot(g, 'r1'); await g.click('a:has-text("接著寫")'); await g.wait_for_timeout(80); assert '今年先往哪裡走' in await g.inner_text('h1'); await shot(g, 'r2')
    await g.click('.pt a >> nth=0'); await g.wait_for_timeout(80); assert '你想成為怎樣的人' in await g.inner_text('h1'); await go(g, 'start-1'); await g.wait_for_timeout(80); assert '接著寫：今年先往哪裡走' in await g.inner_text('main'); await shot(g, 'r3')
    # 停在前面的頁重新打開，也會到還沒寫的那一頁，而且進度不會被改小
    await go(g, 'start-2'); await g.clock.run_for(1500); await g.reload(); await g.wait_for_timeout(500); assert await g.evaluate('location.hash') == '#start-6' and (await db(g))['vision']['at'] == 6
    await go(g, 'start-4'); await g.wait_for_timeout(100); assert '做喜歡的工作' in await g.input_value('#vision_wed')
    # 全貌：合併、復原、以後再說、拿回來
    await nxt(g); await g.wait_for_timeout(100); assert '你有 7 個' in await g.inner_text('h1'); await g.click('[data-lt="6"]'); assert '你有 6 個' in await g.inner_text('h1'); await shot(g, 'h5')
    i3 = await g.evaluate("[...document.querySelectorAll('.vl input')].findIndex(e=>e.value==='說話溫和')"); await g.click(f'[data-mg="{i3}"]'); await shot(g, 'h5b'); await g.click('[data-mw="1"]'); assert '你有 5 個' in await g.inner_text('h1') and await g.input_value('#ov1') == '有表達力、說話溫和'
    await g.click('#undo'); assert '你有 6 個' in await g.inner_text('h1'); await g.click(f'[data-mg="{i3}"]'); await g.click('[data-mw="1"]'); await g.fill('#ov1', '有表達力')
    await g.click('[data-bk]'); assert '你有 6 個' in await g.inner_text('h1'); await g.click('[data-lt="4"]'); assert '你有 5 個' in await g.inner_text('h1'); await g.fill('#vision_say', '說話清楚的人')
    # 選一個
    await nxt(g); await g.wait_for_timeout(100); await g.click('[data-sta="0"]'); await g.click('[data-sta="1"]'); await g.click('[data-sta="2"]'); assert await g.locator('[data-sta][aria-pressed=true]').count() == 2; await g.click('[data-sta="0"]'); await shot(g, 'h6')
    await nxt(g); await g.wait_for_timeout(100); assert '太大' in await g.inner_text('main') and '今年先走：有表達力' in await g.inner_text('main'); await shot(g, 'g4'); await nxt(g); await g.wait_for_timeout(100); assert '有表達力' in await g.inner_text('.up1')
    await g.fill('#vision_act1', '自己寫的'); await g.click('summary:has-text("找你的 AI")'); await g.click('[data-cp]'); t = await g.evaluate('navigator.clipboard.readText()'); assert '說話清楚的人' in t and '有表達力' in t and '1–3 月' in t; print(t)
    await g.click('[data-pb]'); await g.fill('[data-raw]', '亂七八糟'); await g.clock.run_for(1600); assert '分不出' in await g.inner_text('.aic'); await g.fill('[data-raw]', REPLY); await g.clock.run_for(200)
    assert await g.input_value('#pvgoal') == '主持 3 次會議，每次都有議程', await g.input_value('#pvgoal'); await shot(g, 'g5'); await g.fill('#pvsee', '主持 10 次會議'); await g.click('[data-take]')
    d = await db(g); assert d['vision']['act1'] == '自己寫的' and d['vision']['see1'] == '主持 10 次會議' and d['season-1']['g1_goal'].startswith('主持 3 次') and d['season-1']['g1_fin'] == '三份議程都留著', d
    await g.click('#undo'); d = await db(g); assert not d['vision']['see1']; 
    await g.click('summary:has-text("找你的 AI")'); await g.click('[data-pb]'); await g.fill('[data-raw]', REPLY); await g.clock.run_for(200); await g.check('[data-sw=act]'); await g.click('[data-take]'); assert (await db(g))['vision']['act1'] == '開會前先寫好議程'
    await nxt(g); await g.wait_for_timeout(100); await shot(g, 'g6'); await nxt(g); await g.wait_for_timeout(100); await shot(g, 'g7'); await nxt(g); await g.wait_for_timeout(100); await shot(g, 'g8'); assert '主持 12 次會議' in await g.inner_text('main')
    await nxt(g); await g.wait_for_timeout(100); assert '今年的方向：有表達力' in await g.inner_text('main') and not await g.locator('.nx').count()
    await go(g, 'season-1'); await g.wait_for_timeout(100); assert '今年：主持 12 次會議' in await g.inner_text('main'); await go(g, 'month-1'); await g.wait_for_timeout(100); assert '這一季：主持 3 次' in await g.inner_text('main'); await shot(g, 'g10')
    # 改願景、改方向：直接改就存
    # 整句的願景：寫、再寫一個、清掉就不見、不會混進年度目標、搜尋找得到
    await go(g, 'vision'); await g.wait_for_timeout(100); d0 = await g.locator('.dir').count(); L = '想要一個家，窗邊有一張大桌子。\n朋友隨時可以來吃飯，也可以什麼都不說，一起待著。'
    await g.fill('#vision_hope0', L); await g.click('[data-newh]'); assert await g.evaluate('document.activeElement.id') == 'vision_hope1'; await g.fill('#vision_hope1', '第二個'); await shot(g, 'hope'); assert await g.locator('.dir').count() == d0
    await g.fill('#vision_hope0', ''); await go(g, 'today'); await g.wait_for_timeout(80); await go(g, 'vision'); await g.wait_for_timeout(80); assert not await g.locator('#vision_hope0').count() and await g.input_value('#vision_hope1') == '第二個' and (await db(g))['vision']['hope1'] == '第二個'
    await go(g, 'search'); await g.wait_for_timeout(80); await g.fill('#sq', '第二個'); assert '我期待的' in await g.inner_text('#sl')
    await go(g, 'vision'); await g.wait_for_timeout(100); await g.fill('#vision_say', '說話清楚的人，可以主持會議、控管時程'); assert (await db(g))['vision']['say'].endswith('控管時程'); await g.wait_for_timeout(50); assert await g.inner_text('#st') in ('已儲存', ''); await shot(g, 'g11')
    # 主攻最多兩個
    assert await g.locator('.goal').count() == 1 and await g.locator('.goal').first.is_visible() and (await g.locator('.goal textarea').first.bounding_box())['y'] < 560
    chip = lambda i: g.locator(f'.chips [data-vo="{i}"]'); await chip(0).click(); await g.click('#vision_star0'); assert await g.locator('.goal').count() == 2 and not await chip(0).count() and not await g.locator('.vo').count()
    await chip(2).click(); await g.click('#vision_star2'); assert not await g.is_checked('#vision_star2') and await g.locator('.goal').count() == 2; await chip(2).click(); assert not await g.locator('.vo').count()
    await g.click('.goal >> nth=0 >> summary:has-text("更多")'); await g.click('#vision_star0'); assert await g.locator('.goal').count() == 1 and await g.input_value('.vo .dir') == '有智慧'
    await g.click('[data-newd]'); await g.click('.vo .ck input'); assert '先寫下名字' in await g.inner_text('#toast') and await g.locator('.goal').count() == 1; await g.click('text=收起來')
    # 一月：提醒月、週
    await db(g); st = await g.evaluate("localStorage['planner27-local']"); g = await new('2027-01-04T10:00:00+08:00'); await g.evaluate("s=>localStorage['planner27-local']=s", st); await g.goto('about:blank'); await g.goto(PAGE); await g.wait_for_timeout(400)
    assert '寫這個月' in await g.inner_text('.nx'); await g.click('.nx a'); await g.fill('#month-01_g1_goal', '主持 1 次'); await go(g, 'day'); await g.wait_for_timeout(100); assert '寫這週' in await g.inner_text('.nx'); await g.click('.nx a'); await g.wait_for_timeout(100); assert '這個月：主持 1 次' in await g.inner_text('main')
    # 特質那一句可以直接變成平常會做
    g = await new(); await go(g, 'start-6'); await g.wait_for_timeout(80); await shot(g, 'e6'); await g.fill('#adl', '養寵物'); await g.keyboard.press('Enter'); await g.click('[data-sta]'); assert await g.locator('[data-sta][aria-pressed=true]').count() == 1
    g = await new(); await go(g, 'start-2'); await g.wait_for_timeout(80); await g.click('[data-tr=有品味]'); await go(g, 'start-3'); await g.wait_for_timeout(80); await g.click('[data-own]'); await g.fill('#vision_v0', '說得出好在哪裡'); await go(g, 'start-8'); await g.wait_for_timeout(80); await shot(g, 'h8'); await g.click('[data-usev]'); assert await g.input_value('#vision_act0') == '說得出好在哪裡'
    # 選項固定在原位：選了、取消、放到以後再說，都不會不見，拿回來時寫過的還在
    g = await new(); await go(g, 'start-2'); await g.wait_for_timeout(80); W = lambda: g.locator('.chips >> nth=0').locator('button').all_inner_texts(); w0 = await W(); assert len(w0) == 16
    await g.click('text="自在"'); await g.fill('#adp', '很冷靜'); await g.keyboard.press('Enter'); assert await W() == w0 + ['很冷靜']
    await go(g, 'start-3'); await g.wait_for_timeout(80); await g.click('[data-own]'); await g.locator('main textarea').first.fill('不怕別人怎麼看'); await go(g, 'start-2'); await g.wait_for_timeout(80); await g.click('text="自在"'); assert await W() == w0 + ['很冷靜'] and await g.locator('[data-rmd]').count() == 1
    await shot(g, 'k2'); await g.click('text="自在"'); assert any(v == '不怕別人怎麼看' for v in (await db(g))['vision'].values()) and await g.locator('[data-rmd]').count() == 2
    # 沒有上限：16 個全選，再自己加；目標頁可以一直加
    g = await new(); await go(g, 'start-2'); await g.wait_for_timeout(80)
    for _ in range(16): await g.click('[data-tr] >> nth=0')
    await g.fill('#adp', '第十七個'); await g.keyboard.press('Enter'); await go(g, 'start-3'); await g.wait_for_timeout(80); assert await g.locator('.dots button').count() == 17; await g.click('[data-ti="16"]'); await g.fill('#vision_v16', '寫得到'); await shot(g, 'n3'); await go(g, 'start-5'); await g.wait_for_timeout(80); assert '你有 17 個' in await g.inner_text('h1'); await go(g, 'start-6'); await g.wait_for_timeout(80); await g.click('[data-sta="16"]'); await shot(g, 'n6')
    await go(g, 'vision'); await g.wait_for_timeout(80); assert await g.input_value('.goal .dir') == '第十七個'; await g.click('[data-newd]'); await g.fill('#dn17', '第十八個'); await g.click('[data-newd]'); await g.fill('#dn18', '第十九個'); await shot(g, 'nv'); assert (await db(g))['vision']['n18'] == '第十九個'
    # 什麼都沒寫，一路按下一步也不會壞
    for w in (390, 320, 1100):
      g = await new(w=w)
      for i in range(1, 12): await go(g, f'start-{i}'); await g.wait_for_timeout(80); await shot(g, f'w{w}-{i}')
    assert not er, er; print('OK')
asyncio.run(main())
