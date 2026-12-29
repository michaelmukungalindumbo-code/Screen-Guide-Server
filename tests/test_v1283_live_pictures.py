# 1.28.3 (29 Dec, the owner: "Why can't the get help feature work like proper screen share?"): the screen as a picture, when the person chose it
import asyncio, base64, time, main
H = dict(x_app_token="tok", x_install_id="livepictures")
run = lambda c: asyncio.run(c)
b64 = lambda b: base64.b64encode(b).decode()
JPG = b"\xff\xd8\xff" + b"a" * 500; WEBP = b"RIFF" + b"\x00\x01\x00\x00" + b"WEBP" + b"b" * 500
s = run(main.live_start(**H)); lid, key = s["id"], s["key"]
def send(pic="", screen=None, key=key): return run(main.live_screen(lid, main.LiveScreen(key=key, screen=screen or {"app": "Clock", "ratio": 2, "items": [{"t": "Alarm", "k": "tap", "x": .1, "y": .1, "w": .2, "h": .1}]}, pic=pic), **H))
def view(): return run(main.live_view(lid)).body
def gone(n):
    try: run(main.live_pic(lid, n))
    except main.HTTPException as e: return e.status_code == 404
    return False
view(); send(b64(WEBP)); w = view(); assert w["pic"] == w["v"] and w["screen"]["items"][0]["t"] == "Alarm", "the picture and its buttons come together"
p = run(main.live_pic(lid, w["pic"])); assert p.body == WEBP and p.media_type == "image/webp" and p.headers["Cache-Control"] == "no-store" and p.headers["X-Content-Type-Options"] == "nosniff"
first = w["pic"]; send(b64(JPG)); assert run(main.live_pic(lid, first)).body == WEBP and run(main.live_pic(lid, first + 1)).media_type == "image/jpeg", "the one before stays a moment"
send(b64(JPG)); assert gone(first) and len(main.LIVE[lid]["pics"]) == 2, "only the newest two are kept"
# An older app, or "only the words": no picture, and none is left
send(); w = view(); assert w["pic"] == 0 and w["screen"]["items"] and main.LIVE[lid]["pics"] == {}
# A bank, a password: no picture, whatever the phone sends, and the ones before it are gone
send(b64(JPG)); send(b64(JPG), {"private": True, "app": "a bank"}); assert view()["pic"] == 0 and main.LIVE[lid]["pics"] == {} and view()["screen"] == {"private": True, "app": "a bank"}
# Only pictures, and small ones: never a page or a script
for bad in ("x", "%%%", b64(b"<html><script>"), b64(b"<svg onload=x>"), b64(b"GIF89a" + b"a" * 90), b64(JPG + b"a" * main._LIVE_PIC)):
    send(bad); assert view()["pic"] == 0 and view()["screen"]["items"], bad[:20]
# Only the phone that started it can send
try: send(b64(JPG), key="wrong"); raise SystemExit("someone else sent a picture")
except main.HTTPException as e: assert e.status_code == 403
# Nobody looks any more: the pictures go. And when it ends.
send(b64(JPG)); main.LIVE[lid]["helper_seen"] = time.time() - 61; main._live_pics_tidy(time.time()); assert main.LIVE[lid]["pics"] == {}
view(); send(b64(JPG)); assert main.LIVE[lid]["pics"]; last = main.LIVE[lid]["v"]; run(main.live_end(lid, main.LiveScreen(key=key), **H)); assert main.LIVE[lid]["pics"] == {} and gone(last)
# All pictures together stay small: the phone heard from longest ago gives way
main._LIVE_PICS = 1200; ids = []
for i in range(3):
    h = dict(x_app_token="tok", x_install_id="many%d" % i); n = run(main.live_start(**h)); ids.append(n["id"]); run(main.live_view(n["id"]))
    run(main.live_screen(n["id"], main.LiveScreen(key=n["key"], screen={"items": []}, pic=b64(JPG)), **h)); main.LIVE[n["id"]]["seen"] = time.time() - 10 + i
main._live_pics_tidy(time.time()); assert [bool(main.LIVE[i]["pics"]) for i in ids] == [False, True, True]
# A place on the picture where the phone names no button
s = run(main.live_start(x_app_token="tok", x_install_id="spot")); lid = s["id"]
run(main.live_point(lid, main.LivePoint(x=.1, y=.1, w=.1, h=.1, spot=True, label="x"))); run(main.live_point(lid, main.LivePoint(x=.1, y=.1, w=.1, h=.1, label="Alarm")))
a, b = main.LIVE[lid]["points"]; assert a["spot"] is True and a["label"] == "" and "spot" not in b and b["label"] == "Alarm"
# The page says what is shown, for both ways
page = run(main.live_page(lid)).body
for w in ("Only the words on their screen, never pictures.", "A picture of their screen, each time it changes.", "Long numbers are painted over."): assert w in page, w
priv = run(main.privacy()).body; assert "never pictures" not in priv and "a picture of your screen, each time it changes" in priv and "numbers inside a photo" in priv
print("their screen as a picture: only when chosen, only pictures, never a private screen, and nothing stays")
