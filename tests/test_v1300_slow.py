# 1.30.0 (the owner, 30 Dec: "when I tried using independent mobile networks, MTN and Airtel, I found that the response time is taking forever").
# On a weak network a new page took ten seconds and more to reach the helper: the picture was heavy, was sent again for our own ring, had to be asked
# for in one more trip, and after 8 quiet seconds the helper counted as gone.
import asyncio, base64, re, shutil, subprocess, time, main
H = dict(x_app_token="tok", x_install_id="slow"); run = asyncio.run; WEBP = b"RIFF\x00\x01\x00\x00WEBP" + b"b" * 500; b64 = lambda b: base64.b64encode(b).decode()
s = run(main.live_start(**H)); lid, key, L = s["id"], s["key"], main.LIVE[s["id"]]; assert s["same"] == 1, "the app is told what this server knows"
page = lambda n="Scan", **k: {"app": "Files", "ratio": 2.2, "items": [{"t": n, "k": "tap", "x": .5, "y": .5, "w": .2, "h": .05}], **k}
def phone(**k): return run(main.live_screen(lid, main.LiveScreen(key=key, **k), **H))
def view(**k): return run(main.live_view(lid, **k)).body
view(); phone(screen=page(), pic=b64(WEBP), seq=1)
# The picture comes with the answer; a page that has it does not get it again; an older page still asks for it
w = view(p=0); assert w["img"] == "data:image/webp;base64," + b64(WEBP) and w["from"] == w["v"] == 1 and w["pic"] == 1; assert view(v=1, p=1)["img"] == "" and "img" not in view() and run(main.live_pic(lid, 1)).body == WEBP
# Only our own ring is new: the words and the ring, and the same picture
r = phone(screen=page(clean=True, ring=[.5, .5, .2, .05]), same=True, seq=2); assert "again" not in r; w = view(v=1, p=1)
assert w["v"] == 2 and w["img"] == "" and w["from"] == 1 and w["pic"] == 2 and w["screen"]["ring"]; assert run(main.live_pic(lid, 2)).body == WEBP; assert view(v=1, p=0)["img"], "a page that lost it gets it"
L["pics"] = {}; assert phone(screen=page(), same=True, seq=3)["again"] == 1, "the picture is gone: the phone sends it again"
# A new page on a slow network: its words first, the picture in a moment. An older screen that comes late changes nothing.
phone(screen=page("Upload"), coming=True, seq=5); w = view(p=1); assert w["screen"]["coming"] is True and w["pic"] == 0 and w["screen"]["items"][0]["t"] == "Upload"
phone(screen=page("Scan"), pic=b64(WEBP), seq=4); assert view()["screen"]["items"][0]["t"] == "Upload" and view()["pic"] == 0, "the page before came later"
phone(screen=page("Upload"), pic=b64(WEBP), seq=6); w = view(p=1); assert "coming" not in w["screen"] and w["img"] and w["pic"]
phone(screen={"private": True, "app": "Bank"}, coming=True, seq=7); assert view()["screen"] == {"private": True, "app": "Bank"} and L["pics"] == {}, "a private page stays private"
phone(screen=page(), pic=b64(WEBP), seq=8); phone(screen={"private": True, "app": "Bank"}, same=True, seq=9); assert L["pics"] == {} and view()["screen"] == {"private": True, "app": "Bank"}
phone(screen=page()); assert view()["screen"]["items"], "an app before 0.9 has no numbers"
# Whose network is slow
phone(screen=page(), pic=b64(WEBP), seq=10, took=900); assert view(p=0)["slow"] == 0; phone(screen=page(), pic=b64(WEBP), seq=11, took=6500); assert view(p=0)["slow"] == 1 and main.STATS["live_up_quick"] and main.STATS["live_up_very_slow"]
# A helper whose line is slow is still there after 15 seconds; one who closed the page is not
L["helper_seen"] = time.time() - 15; assert phone()["helper"] is True; L["helper_seen"] = time.time() - 25; assert phone()["helper"] is False
view(); assert phone()["helper"] is True; run(main.live_left(lid)); assert phone()["helper"] is False; L["helper_seen"] = 0; run(main.live_pic(lid, L["v"])); assert phone()["helper"] is True, "they are getting a picture"
# A tap sent twice is one tap
tap = dict(x=.5, y=.5, w=.2, h=.05, label="Scan"); a = run(main.live_point(lid, main.LivePoint(cid="t1", **tap))); assert run(main.live_point(lid, main.LivePoint(cid="t1", **tap))) == a and len(L["points"]) == 1
b = run(main.live_point(lid, main.LivePoint(cid="t2", **tap))); assert b["id"] == a["id"] + 1; run(main.live_point(lid, main.LivePoint(**tap))); run(main.live_point(lid, main.LivePoint(**tap))); assert len(L["points"]) == 4, "a page from before has no numbers"
for i in range(30): run(main.live_point(lid, main.LivePoint(cid="n%d" % i, **tap)))
assert len(L["cids"]) <= 11, "only the newest are remembered"
run(main.live_end(lid, main.LiveScreen(key=key), **H))
for f in (main.live_left(lid),):
    try: run(f); raise SystemExit("it has ended")
    except main.HTTPException as e: assert e.status_code == 404
# The page: sends a lost tap again with the same number, twice at most, and says whose network is slow
js = main._LIVE_PAGE.split("<script>")[1].split("</script>")[0]
for w in ("Your network is slow", "Their network is slow", "The picture is coming", '"/left"', "pagehide", "&p="): assert w in js, w
if not shutil.which("node"): print("no node here: the page's sending was not run"); raise SystemExit
part = js[js.index("let slowAt"):js.index("async function point(")]
code = """const ID = "abcdefgh"; let over = false; const said = [], ok = t => said.push(t); const real = setTimeout; globalThis.setTimeout = (f, ms) => real(f, ms / 100); let n = 0; const ids = new Set();
globalThis.fetch = (u, o) => new Promise((yes, no) => { ids.add(JSON.parse(o.body).cid); o.signal.addEventListener("abort", () => no(new Error("abort"))); if (++n >= WORKS) yes({ok: true, status: 200, json: async () => ({id: 7})}); });
%s
send({label: "Scan"}).then(([r, j]) => console.log("ok", j.id, n, ids.size, said.length, slow()), () => console.log("no", n, ids.size, said.length));""" % part
def node(works): return subprocess.run(["node", "-e", code.replace("WORKS", str(works))], capture_output=True, text=True, check=True, timeout=30).stdout.strip()
assert node(1) == "ok 7 1 1 0 false", node(1); assert node(3) == "ok 7 3 1 2 true", node(3); assert node(99) == "no 3 1 2", node(99)
print("a weak network: the picture once, the words first, one tap is one tap, and nobody is gone who is only slow")
