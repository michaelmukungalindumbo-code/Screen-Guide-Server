# The owner, 1 Jan, a picture of the message with the help link: "Why is it still showing screen guide? Isn't it supposed to be an independent app".
# Ngeya's links have Ngeya's own web address; ScreenGuide's stay as they are, and so do those of an app that says nothing. The helper's page and
# Ngeya's privacy policy ask for everything at the address they were opened at, so they work the same from both.
import asyncio, re
import main
main._check = lambda *a, **k: "t"
H = dict(x_app_token="t", x_install_id="i")
start = lambda b=None: asyncio.run(main.live_start(b, **H))
a = start(main.LiveStart(app="Ngeya")); assert a["url"] == "https://ngeya.pages.dev/live/" + a["id"], a["url"]
for b in (None, main.LiveStart(app="ScreenGuide"), main.LiveStart(app="Another")): main.LIVE.clear(); r = start(b); assert r["url"] == main.PUBLIC_URL + "/live/" + r["id"], r["url"]
assert set(main._LIVE_HOMES) <= set(main._LIVE_APPS) and all(re.fullmatch(r"https://[a-z0-9.-]+", u) for u in main._LIVE_HOMES.values())
# Nothing in the helper's page names an address of its own, or the other app
main.LIVE.clear(); a = start(main.LiveStart(app="Ngeya")); page = asyncio.run(main.live_page(a["id"])); page = getattr(page, "body", page); page = page.decode() if isinstance(page, bytes) else str(page)
assert "(Ngeya)" in page and "onrender" not in page and "Render" not in page, "the page names the server"
assert [u for u in re.findall(r"https?://[^\s\"'`)]+", page) if "www.w3.org" not in u] == []
print("Ngeya's links have Ngeya's own address; all others stay")
