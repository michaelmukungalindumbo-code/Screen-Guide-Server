# 1.28.1 (28 Dec, the owner's recording of "Get help from someone"): the helper's page. It showed cut words in tiny boxes, "(typed)", and
# the phone inside itself when the link was opened on the same phone.
import asyncio, re, main
H = dict(x_app_token="tok", x_install_id="livepage")
run = lambda c: asyncio.run(c)
s = run(main.live_start(**H)); page = run(main.live_page(s["id"])).body
assert "<title>Help on their phone (ScreenGuide)</title>" in page, "the app knows the page by this title"
for w in ("Tap what they should tap.", "never tap for them", "money apps are never shown", "Long numbers show as", "List of buttons", "Write to them", "Box to type in", "You opened this link on the same phone", "Scroll down", "They can stop at any time"):
    assert w in page, w
assert '"your own page"' in page, "what the app sends when the page is on its own screen"
assert "__ID__" not in page and s["id"] in page
# 1.28.2 (29 Dec): the helper waited for a ring on his own phone; and the other phone stayed on ScreenGuide's page, which the helper never sees
for w in ("You are the helper.", "The ring shows on their phone, not on yours", "They are still in ScreenGuide", "Ask them now", "They are on their home screen"): assert w in page, w
asked = re.search(r'point\(null, "(Please go to your home screen[^"]*)"\)', page).group(1); assert len(asked) <= 160, "the phone gets all of it"
# What is on their screen is only ever put in as plain words (it could hold < or a script)
js = page.split("<script>")[1]
html = re.findall(r"innerHTML\s*=\s*([^;]*)", js); assert len(html) >= 4
for h in html: assert re.fullmatch(r"(?:ls\.innerHTML\s*=\s*)?(?:\"[^\"]*\"|'[^']*')", h.strip()), "only fixed words: " + h[:120]
assert "\u2014" not in page, "no long dashes in words people read"
# The phone says that its own screen shows this page: nothing else of it is kept
key = s["key"]; run(main.live_screen(s["id"], main.LiveScreen(key=key, screen={"private": True, "app": "your own page", "items": [{"t": "x"}]}), **H))
assert run(main.live_view(s["id"])).body["screen"] == {"private": True, "app": "your own page"}
print("the helper's page ok")
