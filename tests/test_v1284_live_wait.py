# 1.28.4 (29 Dec, the owner's phone and tablet: about four seconds from the helper's tap to the ring in the picture): the answer comes when there is
# something new, not at the next question.
import asyncio, time, main
H = dict(x_app_token="tok", x_install_id="livewait")
scr = {"app": "Clock", "ratio": 2, "items": [{"t": "Alarm", "k": "tap", "x": .1, "y": .1, "w": .2, "h": .1}]}
async def go():
    s = await main.live_start(**H); lid, key = s["id"], s["key"]
    phone = lambda **k: main.live_screen(lid, main.LiveScreen(key=key, **k), **H)
    async def later(sec, job): await asyncio.sleep(sec); await job()
    async def timed(job): t = time.time(); return await job, time.time() - t
    # The helper's page waits for the next screen, and has it as soon as it comes
    (r, took), _ = await asyncio.gather(timed(main.live_view(lid, 0, 8)), later(.3, lambda: phone(screen=scr)))
    assert r.body["v"] == 1 and r.body["screen"]["app"] == "Clock" and .25 < took < 1, took
    r, took = await timed(main.live_view(lid, 0, 8)); assert r.body["v"] == 1 and took < .1, "there is one already: at once"
    r, took = await timed(main.live_view(lid, 1, .3)); assert r.body["screen"] is None and .25 < took < 1, "nothing new: an answer all the same"
    # The phone waits for what the helper points at
    (r, took), _ = await asyncio.gather(timed(phone(last_point=0, wait=5)), later(.3, lambda: main.live_point(lid, main.LivePoint(say="Go back"))))
    assert r["point"]["say"] == "Go back" and r["helper"] and .25 < took < 1, took
    r, took = await timed(phone(last_point=0, wait=5)); assert r["point"]["id"] == 1 and took < .1
    r, took = await timed(phone(last_point=1, wait=.3)); assert r["point"] is None and .25 < took < 1
    # A phone with an older app does not wait; and with a screen to send nothing waits
    r, took = await timed(phone(last_point=1)); assert took < .1; r, took = await timed(phone(last_point=1, screen=scr, wait=5)); assert took < .1
    # While they wait, both count as being there
    main.LIVE[lid]["helper_seen"] = main.LIVE[lid]["seen"] = 0
    await asyncio.gather(main.live_view(lid, 2, .4), later(.2, lambda: asyncio.sleep(0))); assert time.time() - main.LIVE[lid]["helper_seen"] < 1
    # The helper comes while the phone waits: the phone is told at once. The same when it ends.
    main.LIVE[lid]["helper_seen"] = 0
    (r, took), _ = await asyncio.gather(timed(phone(last_point=1, wait=5)), later(.3, lambda: main.live_view(lid, 0))); assert r["helper"] is True and took < 1
    async def ended(job):
        try: await job
        except main.HTTPException as e: return e.status_code
    a, b, _ = await asyncio.gather(ended(main.live_view(lid, main.LIVE[lid]["v"], 8)), ended(phone(last_point=1, wait=5)), later(.3, lambda: main.live_end(lid, main.LiveScreen(key=key), **H)))
    assert a == 404 and b == 404
t = time.time(); asyncio.run(go()); assert time.time() - t < 8
# Nobody can keep a line open for long
s = asyncio.run(main.live_start(x_app_token="tok", x_install_id="long")); main.LIVE[s["id"]]["ended"] = False
class Clock:   # a clock that runs a second at each look
    now = 0
    def time(self): Clock.now += 1; return Clock.now
real, main.time = main.time, Clock()
try: asyncio.run(main._live_wait(main.LIVE[s["id"]], "seen", lambda: False, 9999)); assert Clock.now < 20
finally: main.time = real
page = main._LIVE_PAGE; assert "/view?wait=8&v=" in page and "if (!r.ok) throw" in page and "#ok.top" in page
print("both sides hear at once when there is something new")
