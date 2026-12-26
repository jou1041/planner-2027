import asyncio,datetime,os,pathlib
PAGE=(pathlib.Path(__file__).resolve().parent.parent/'artifact'/'index.html').as_uri()
from playwright.async_api import async_playwright
MOCK='''window.__db=JSON.parse(sessionStorage.db||'{"vision":{"title":"我的願景","n0":"有錢|有閒","v0":"說明"},"day-2027-01-01":{"mood":2,"gain":"","time":"zzzz............................................"}}');const L=[];const fire=()=>{sessionStorage.db=JSON.stringify(__db);L.forEach(f=>f({docs:Object.keys(__db).sort().map(id=>({id,data:()=>structuredClone(__db[id])})),metadata:{fromCache:false}}))};window.__fire=fire;
window.claude={use:async n=>({db:{collection:p=>({onSnapshot:f=>{L.push(f);setTimeout(fire,80)},doc:id=>({get:async()=>({exists:!!__db[id],metadata:{fromCache:false}}),set:async v=>{__db[id]=v;fire()},update:async v=>{if(!__db[id])throw{code:'invalid_argument'};Object.assign(__db[id],v);fire()},delete:async()=>{delete __db[id];fire()}})})},user:{id:async()=>'u1'},assets:{upload:async b=>({id:'x1'})},sample:Object.assign(async q=>{(window.__q??=[]).push(q);return{text:'把每一筆錢花去哪裡寫下來。\\n例子：買飲料也記。'}},{json:async q=>{(window.__q??=[]).push(q);return['一','二','三','四','五']}}),downloads:{save:async o=>{window.__dl=o.data}}}[n]||null)};'''

async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or None); er=[]
    async def new(dt,w=390,h=800):
      c=await b.new_context(viewport={'width':w,'height':h},timezone_id='Asia/Taipei',has_touch=w<700); await c.add_init_script(MOCK); g=await c.new_page(); g.set_default_timeout(5000)
      g.on('pageerror',lambda e:er.append(str(e))); await g.clock.install(time=datetime.datetime.fromisoformat(dt)); await g.goto(PAGE); await g.wait_for_timeout(600); return g
    async def go(g,h,f=None):
      await g.evaluate(f"location.hash='{h}'"); await g.wait_for_timeout(200); w=await g.evaluate('[document.documentElement.scrollWidth,innerWidth]')
      if w[0]>w[1]: print('OVERFLOW',h,w)
      if f: await g.screenshot(path=f'/tmp/{f}.png',full_page=True)
    g=await new('2026-12-25T23:40:00+08:00')
    print('date',(await g.inner_text('.date')).replace('\n',' ')); await g.screenshot(path='/tmp/u1.png',full_page=True)
    await g.click('[data-move]'); await g.wait_for_timeout(1500); print('moved',await g.evaluate('JSON.stringify(__db)'))
    await g.click('#undo'); await g.wait_for_timeout(1500); print('undone',await g.evaluate('JSON.stringify(__db)')); await g.click('[data-move]'); await g.wait_for_timeout(300)
    await g.click('summary:has-text("補畫")'); await g.click('[data-brush=l]'); await g.click('[data-now]'); await g.wait_for_timeout(300); print('now',await g.evaluate("[...document.querySelectorAll('#g button')].map(x=>x.querySelector('i')?.dataset.c||'.').join('')"), await g.inner_text('#toast'))
    await g.click('.go'); await g.wait_for_timeout(200); await g.screenshot(path='/tmp/u2.png')
    await g.click('text=下一題'); await g.wait_for_timeout(200); await g.click('[data-ask]'); await g.wait_for_timeout(300); await g.screenshot(path='/tmp/u3.png'); await g.click('[data-use]'); print('plain',await g.input_value('textarea[data-k=plain]'))
    await g.click('text=下一題'); await g.wait_for_timeout(200); await g.fill('textarea[data-k=gain]','先問要做什麼決定'); await g.click('text=下一題'); await g.wait_for_timeout(200); await g.fill('textarea[data-k=diary]','好'); await g.screenshot(path='/tmp/u4.png'); await g.click('text=下一題'); await g.wait_for_timeout(200)
    await g.fill('textarea[data-k=step]','整理訪綱'); await g.click('text=完成 >> nth=-1'); await g.wait_for_timeout(300); await g.screenshot(path='/tmp/u5.png')
    await go(g,'day-2026-12-25'); print('done marks',await g.locator('.prog .ok').count())
    for a in('idea','gain','diary'):
      await g.click('#fab'); await g.click(f'[data-q={a}]'); await g.fill('#qi','速記'+a); 
      if a=='idea': await g.screenshot(path='/tmp/u6.png')
      await g.click('#qf .pri'); await g.wait_for_timeout(200)
    await g.wait_for_timeout(1500); print(await g.evaluate('JSON.stringify(__db)'))
    await go(g,'ideas'); await g.click('[data-up]'); await g.wait_for_timeout(200); await g.click('#fab'); await g.click('#qc button >> nth=3'); await g.fill('#qi','做了首頁'); await g.click('#qf .pri'); await g.wait_for_timeout(200); await g.fill('textarea[data-log$=next]','找一個人試'); await go(g,'day-2026-12-26'); print('sug26',await g.locator('.sug button').all_inner_texts())
    await go(g,'day-2026-12-27'); print('sug',await g.locator('.sug button').all_inner_texts()); await g.click('.sug button >> nth=0'); print(await g.input_value('textarea[data-k=step]'))
    await go(g,'week-0','u7'); await g.click('[data-ask]'); await g.wait_for_timeout(300); print('look',await g.locator('.say').inner_text()); print((await g.evaluate('__q'))[-1])
    await go(g,'week-1'); await go(g,'month-1'); print('fold open',await g.locator('details[open]').count()); await g.fill('#month-01_g1_goal','訪談 3 個人'); await g.click('summary >> nth=0'); await g.click('[data-ask] >> nth=0'); await g.wait_for_timeout(300); print('split',[await g.input_value(f'#month-01_g1_w{i}') for i in range(1,6)]); await g.screenshot(path='/tmp/u8.png',full_page=True)
    await go(g,'season-1','u9'); await go(g,'vision','u10')
    await go(g,'terms'); await g.click('[data-quiz]'); await g.click('[data-show]'); await g.screenshot(path='/tmp/u11.png'); await g.click('[data-know="0"]')
    for h in('projects','books','search','month-12','week-53','day-2027-12-31','write-2027-12-31-5','write-x','day-2027-01-01'): await go(g,h)
    await go(g,'month-1'); print('jan cells',await g.locator('.cal a').count()); await g.wait_for_timeout(1500); await g.reload(); await g.wait_for_timeout(500); print('st',await g.inner_text('#st'))
    k=await new('2027-03-16T14:10:00+08:00',1100,850); print((await k.inner_text('.date')).replace('\n',' ')); await k.screenshot(path='/tmp/u12.png'); 
    k=await new('2027-01-02T01:10:00+08:00'); print('after midnight',(await k.inner_text('.date')).replace('\n',' '))
    print('ERR',er); assert not er
asyncio.run(main())
