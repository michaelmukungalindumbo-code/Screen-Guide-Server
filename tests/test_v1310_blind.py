# 1.31.0 (the owner's test with a helper, 1 Jan): Drive's scanner opened, and the helper went on seeing Drive's old menu. Ngeya 0.14 shows it, or says that it cannot be shown.
import asyncio, main
H = dict(x_app_token="tok", x_install_id="blind"); run = asyncio.run
s = run(main.live_start(**H)); lid, key = s["id"], s["key"]; view = lambda: run(main.live_view(lid, p=0)).body
send = lambda sc, **k: run(main.live_screen(lid, main.LiveScreen(key=key, screen=sc, **k), **H))
view(); send({"app": "Drive", "ratio": 2.2, "items": [{"t": "Scan", "k": "tap", "x": .5, "y": .5, "w": .2, "h": .05}]}); assert view()["screen"]["items"]
was = main.STATS["live_blind_unread"]; send({"private": True, "blind": True, "app": "Drive", "why": "unread", "items": [{"t": "secret", "k": "tap"}]}); assert view()["screen"] == {"private": True, "app": "Drive", "blind": True}, "nothing else of it is kept"
assert main.STATS["live_blind_unread"] == was + 1; n = main.STATS["live_blind_other"]; send({"private": True, "blind": True, "app": "Drive", "why": "Mum wrote: hello"}); assert main.STATS["live_blind_other"] == n + 1 and not any("Mum" in k for k in main.STATS), "only our own words are counted"
send({"private": True, "app": "Bank"}); assert view()["screen"] == {"private": True, "app": "Bank"}, "a private page is still private, and says so"
page = main._LIVE_PAGE
for w in ("This page cannot be shown", "Ask what they see", "They are on a private screen", ".hit:focus-visible{outline:0}"): assert w in page, w
print("a page that cannot be shown: the helper is told, and never sees an old one")
