# 1.28.8 (29 Dec, the owner: "I'm talking about the whole feature", and he chose A): shared tasks are judged by how many finish them, and a task on a
# website opens the page itself, but only a website we know
import asyncio, json, main
run = asyncio.run
def H(who): return dict(x_app_token="tok", x_install_id=who)
C = "com.android.chrome"
STEPS = [{"m": ["Chrome"], "s": {"en": "Tap “Chrome”."}, "a": "home"}] + [{"m": [w], "s": {"en": "Tap “%s”." % w}, "a": C} for w in ("Search", "Results", "Level")]
def post(title="Check exam results", steps=STEPS, who="maker"): return run(main.status_post(main.StatusIn(title=title, steps=steps, name="Michael"), **H(who)))["id"]
sid = post()
def of(who, sid=sid): return {i["id"]: i for i in run(main.like_list(**H(who)))["items"]}[sid]
def code(f):
    try: run(f); return 200
    except main.HTTPException as e: return e.status_code
def ran(who, done): return run(main.like_ran(sid, main.LikeRan(done=done), **H(who)))
def web(url, at=2, n=4, who="maker"): return run(main.like_posted(sid, main.LikePosted(at=at, url=url, n=n), **H(who))).get("web")
# Each phone once; the end reached later counts; stopping after it does not take it back; the maker's own never
assert (ran("a", False)["tried"], ran("a", False)["done"]) == (1, 0); assert (ran("a", True)["tried"], ran("a", False)["done"]) == (1, 1); ran("maker", True)
assert (of("b")["tried"], of("b")["done"], of("b")["weak"]) == (1, 1, False)
# Weak: four tried it, and fewer than half finished. Two of four is not weak.
for who in ("b", "c"): ran(who, False)
assert of("z")["weak"] is False, "three are too few to tell"
ran("d", False); assert (of("z")["tried"], of("z")["done"], of("z")["weak"]) == (4, 1, True) and of("maker")["weak"] is True
ran("b", True); assert of("z")["weak"] is False, "two of four"
ran("e", False); assert of("z")["weak"] is True
# Posted again: the likes and views stay, who finished it starts afresh
run(main.like_set(sid, main.LikeIn(), **H("a"))); run(main.like_seen(sid, **H("a"))); assert post() == sid; assert web("") is None
assert of("maker") == {"id": sid, "likes": 1, "liked": False, "app": C, "tried": 0, "done": 0, "weak": False, "views": 1}
# The page it opens: only its maker says it, and only websites we know
good = "https://www.exams-council.org.zm/results/"
assert web(good) == {"at": 2, "url": good} and of("a")["web"] == {"at": 2, "url": good}; assert web("https://evil.example/", who="a") == {"at": 2, "url": good}, "someone else changes nothing"
assert web("http://exams-council.org.zm") == {"at": 2, "url": "http://exams-council.org.zm"} and web("https://www.moh.gov.zm/a/b-c") and web("https://lms.unza.ac.zm/")
ecz = "https://estatements.exams-council.org.zm:8000/"; assert web(ecz) == {"at": 2, "url": ecz}, "ECZ's own results page (the owner's recording, 29 Dec)"
for bad in ("", "https://eczresults.com/", "https://exams-council.org.zm.evil.com/", "https://evilexams-council.org.zm/", "https://notgov.zm/", "https://gov.zm@evil.com/", "https://evil.com/#.gov.zm", "https://evil.com:8000/a.gov.zm", "https://a.gov.zm:x/", "https://a.gov.zm:8000@evil.com/", "https://a.gov.zm/?next=evil.com",
            "javascript:alert(1)//a.gov.zm", "ftp://a.gov.zm/", "https://a.gov.zm/pupil/20261234567", "https://a.gov.zm/<b>", "https://A.gov.zm/ x", "https://a.gov.zm/" + "a" * 200): assert web(bad) is None, bad
assert web(good, at=0)["at"] == 0, "it begins on the website"
assert web(good, at=-1) is None and web(good, at=4) is None and web(good, n=3) is None, "other steps than the posted ones"; assert "web" not in of("a")
# Nobody's name; and a task that is not there
kept = json.dumps(main._store.kv_get("likes", sid)); assert "maker" not in kept and "Michael" not in kept
assert code(main.like_ran("ZZZZZZ", main.LikeRan(), **H("a"))) == 404 and code(main.like_posted("ZZZZZZ", main.LikePosted(), **H("maker"))) == 404
async def many(): await asyncio.gather(*[main.like_ran(sid, main.LikeRan(done=i % 2 == 0), **H("p%d" % i)) for i in range(30)])
run(many()); assert (of("a")["tried"], of("a")["done"]) == (30, 15)
page = run(main.privacy()).body; assert "followed it to the end" in page and "the address of its first page is kept with it" in page
print("shared tasks: how many finished, a failing one is weak, and only websites we know are opened")
