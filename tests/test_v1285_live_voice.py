# 1.28.5 (29 Dec, the owner: "how can the person receiving instructions communicate ... they may find challenges", "voice notes can do")
import asyncio, base64, time, main
H = dict(x_app_token="tok", x_install_id="livevoice")
run = lambda c: asyncio.run(c)
b64 = lambda b: base64.b64encode(b).decode()
M4A = b"\x00\x00\x00\x20ftypM4A " + b"a" * 400; WEBM = b"\x1a\x45\xdf\xa3" + b"b" * 400; OGG = b"OggS" + b"c" * 400
s = run(main.live_start(**H)); lid, key = s["id"], s["key"]
def answer(key=key, **k): return run(main.live_answer(lid, main.LiveAnswer(key=key, **k), **H))
def view(**k): return run(main.live_view(lid, **k)).body
def code(f):
    try: f()
    except main.HTTPException as e: return e.status_code
    return 200
view()
# One tap: a few words
answer(say="  I don't   see it "); w = view(a=0); assert w["answers"] == [{"id": 1, "say": "I don't see it", "voice": 0}] and w["answer"] == 1
assert view(a=1)["answers"] == [] and view()["answers"] == [], "each answer once; a page from before is not told"
# A voice note, played by the helper's page
answer(voice=b64(M4A)); n = view(a=1)["answers"][0]["voice"]; p = run(main.live_voice(lid, n))
assert p.body == M4A and p.media_type == "audio/mp4" and p.headers["Cache-Control"] == "no-store" and p.headers["X-Content-Type-Options"] == "nosniff"
# The helper speaks: the phone is told with the next point
phone = lambda **k: run(main.live_screen(lid, main.LiveScreen(key=key, **k), **H))
r = run(main.live_point(lid, main.LivePoint(voice=b64(WEBM)))); q = phone()["point"]; assert q["id"] == r["id"] and run(main.live_voice(lid, q["voice"])).body == WEBM and run(main.live_voice(lid, q["voice"])).media_type == "audio/webm"
assert "Update ScreenGuide" in q["say"], "an app that cannot play it says so"
# Only sound, and not too much of it
for bad in ("x", "%%%", b64(b"<html>" + b"a" * 400), b64(M4A[:50]), b64(M4A + b"a" * main._LIVE_VOICE)):
    assert code(lambda: answer(voice=bad)) == 400 and code(lambda: run(main.live_point(lid, main.LivePoint(voice=bad)))) == 400, bad[:20]
# Only the phone that started it can answer for them
assert code(lambda: answer(key="wrong", say="Yes")) == 403 and code(lambda: run(main.live_voice(lid, 99))) == 404
# The newest three each way are kept
for i in range(4): answer(voice=b64(M4A + bytes([i]))); run(main.live_point(lid, main.LivePoint(voice=b64(OGG))))
v = main.LIVE[lid]["voice"]; assert sorted(x[0] for x in v.values()) == ["helper"] * 3 + ["phone"] * 3 and code(lambda: run(main.live_voice(lid, n))) == 404 and len(main.LIVE[lid]["answers"]) == 5
# "They see your ring": the phone says which point is on its screen
last = run(main.live_point(lid, main.LivePoint(x=.1, y=.1, w=.1, h=.1, label="Alarm")))["id"]; phone(last_point=last, shown=last); assert view()["shown"] == last
phone(shown=1); phone(shown=9999); assert view()["shown"] == last, "never back, nor one that was never sent"
# "They are speaking": until they send it or stop, and never for ever
answer(speaking=True); assert view()["speaking"] == 1; answer(say="Yes"); assert view()["speaking"] == 0; answer(speaking=True); main.LIVE[lid]["speaking"] -= 71; assert view()["speaking"] == 0
# The helper hears at once
async def quick():
    async def later(job): await asyncio.sleep(.3); await job
    t = time.time(); a = main.LIVE[lid]["answer"]
    r, _ = await asyncio.gather(main.live_view(lid, main.LIVE[lid]["v"], 8, a=a, sh=last, sp=0), later(main.live_answer(lid, main.LiveAnswer(key=key, say="No"), **H))); assert r.body["answers"][0]["say"] == "No" and time.time() - t < 1
    t = time.time(); p2 = (await main.live_point(lid, main.LivePoint(say="Go back")))["id"]
    r, _ = await asyncio.gather(main.live_view(lid, main.LIVE[lid]["v"], 8, a=a + 1, sh=last, sp=0), later(main.live_screen(lid, main.LiveScreen(key=key, last_point=p2, shown=p2), **H))); assert r.body["shown"] == p2 and time.time() - t < 1
run(quick())
# It ends: no voice is left
some = next(iter(main.LIVE[lid]["voice"])); run(main.live_end(lid, main.LiveScreen(key=key), **H)); assert main.LIVE[lid]["voice"] == {} and main.LIVE[lid]["answers"] == [] and code(lambda: run(main.live_voice(lid, some))) == 404
page = main._LIVE_PAGE
for w in ("They answer", "Speak to them", "They see your ring", "They are speaking to you", "Allow the microphone for this page"): assert w in page, w
assert "short voice notes" in run(main.privacy()).body and "No AI hears them" in run(main.privacy()).body
print("both can speak: heard at once, only by the other one, and gone when it ends")
