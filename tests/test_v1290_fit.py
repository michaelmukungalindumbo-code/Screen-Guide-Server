# 1.29.0 (the owner, 30 Dec, two pictures of the helper's page on a tablet: "It's not polished"): all of their screen in sight, and one ring, which the page draws itself
import asyncio, re, shutil, subprocess, main
H = dict(x_app_token="tok", x_install_id="fit"); run = asyncio.run
s = run(main.live_start(**H)); assert s["ring"] == 1, "the app is told that this page draws the ring"
def send(screen): run(main.live_screen(s["id"], main.LiveScreen(key=s["key"], screen=screen), **H)); return run(main.live_view(s["id"])).body["screen"]
one = {"app": "Files", "ratio": 2.2, "items": [{"t": "Scan", "k": "tap", "x": .5, "y": .5, "w": .2, "h": .05}]}
v = send({**one, "clean": True, "ring": [.5, .5, .2, .05]}); assert v["clean"] is True and v["ring"] == {"x": .5, "y": .5, "w": .2, "h": .05}, v
assert "ring" not in send({**one, "clean": True}), "no ring on their phone now"
old = send({**one, "ring": [.5, .5, .2, .05]}); assert "clean" not in old and "ring" not in old, "an app before 0.7: the ring is in the picture"
for odd in ([2, 0, 1, 1], ["<b>", 0, 1, 1], [0, 0, 1], None, "x", [0, 0, 0, .1], [float("nan"), 0, 1, 1]):
    assert "ring" not in send({**one, "clean": True, "ring": odd}), odd
assert send({"private": True, "app": "Bank", "clean": True, "ring": [0, 0, 1, 1]}) == {"private": True, "app": "Bank"}
page = main._LIVE_PAGE; js = page.split("<script>")[1].split("</script>")[0]
for w in ("Start helping", 'aria-label="Type to them"', 'aria-label="List of buttons"', 'aria-label="How it works, and what you can see"', "Larger", "Smaller"): assert w in page, w
# How wide it is drawn, run as the browser runs it: (room across, room down, words or picture, larger) -> all of it in sight, or as wide as the page
fn = re.search(r"function size\(ratio\) \{.*?\n\}", js, re.S).group(0)
def wide(w, h, pic=True, big=False, ratio=2.2):
    code = "let typing = false, wide = 0, big = %s; const screen = {pic: %s}, $ = () => ({clientWidth: %d, clientHeight: %d});\n%s\nconsole.log(size(%s));" % (str(big).lower(), str(pic).lower(), w, h, fn, ratio)
    return int(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
if not shutil.which("node"): print("no node here: how wide it is drawn was not run"); raise SystemExit
for w, h in ((584, 664), (344, 512), (396, 664), (1084, 640)):   # his tablet, a small phone, a larger phone, a computer
    a = wide(w, h); assert 200 < a <= w - 4 and (a - 8) * 2.2 + 8 <= h - 11, (w, h, a)
assert wide(344, 512, big=True) == 340 and wide(584, 664, big=True) == 520, "larger: it scrolls"
assert wide(764, 214) == 520, "a phone on its side: too small to tap otherwise"; assert wide(344, 512, pic=False) == 340, "words must be read"
print("all of their screen is in sight, with one ring")
