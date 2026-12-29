# 1.28.7 (29 Dec, the owner: "for the person who has posted, they need to see the number of views and likes")
import asyncio, json, main
run = asyncio.run
def H(who): return dict(x_app_token="tok", x_install_id=who)
C = "com.android.chrome"
STEPS = [{"m": ["Chrome"], "s": {"en": "Tap “Chrome”."}, "a": "home"}] + [{"m": [w], "s": {"en": "Tap “%s”." % w}, "a": C} for w in ("Search", "Results")]
sid = run(main.status_post(main.StatusIn(title="Check exam results", steps=STEPS, name="Michael"), **H("maker")))["id"]
def of(who): return {i["id"]: i for i in run(main.like_list(**H(who)))["items"]}[sid]
def code(f):
    try: run(f); return 200
    except main.HTTPException as e: return e.status_code
NONE = {"tried": 0, "done": 0, "weak": False}   # 1.28.8: who finished it
assert of("maker") == {"id": sid, "likes": 0, "liked": False, "app": C, "views": 0, **NONE}
# A phone counts once, however often it looks; the maker's own never
for who in ("a", "b", "a", "a", "maker"): run(main.like_seen(sid, **H(who)))
assert of("maker")["views"] == 2
# Only the maker is told how many looked; the likes are for everyone, to choose a good one
assert "views" not in of("a") and of("a")["likes"] == 0
assert run(main.like_set(sid, main.LikeIn(on=True), **H("a")))["liked"] is True; run(main.like_set(sid, main.LikeIn(on=True), **H("a"))); run(main.like_set(sid, main.LikeIn(on=True), **H("b"))); run(main.like_set(sid, main.LikeIn(on=True), **H("maker")))
assert of("maker")["likes"] == 2 and of("maker")["liked"] is False and of("a")["liked"] is True and of("c") == {"id": sid, "likes": 2, "liked": False, "app": C, **NONE}
assert run(main.like_set(sid, main.LikeIn(on=False), **H("a"))) == {"id": sid, "likes": 1, "liked": False, "app": C, **NONE}; assert of("maker")["views"] == 2, "a like taken back leaves the views"
# Many at the same moment: all of them count
async def many(): await asyncio.gather(*[main.like_seen(sid.lower(), **H("p%d" % i)) for i in range(30)], *[main.like_set(sid, main.LikeIn(), **H("p%d" % i)) for i in range(30)])
run(many()); assert of("maker")["views"] == 32 and of("maker")["likes"] == 31
# No names and nothing of the phone: only the short hash
kept = json.dumps(main._store.kv_get("likes", sid)); assert "maker" not in kept and "Michael" not in kept and set(main._store.kv_get("likes", sid)) == {"seen", "views", "by"}
# A task that is not there; a hidden one; and one its maker removed: its numbers go too
assert code(main.like_seen("ZZZZZZ", **H("a"))) == 404 and code(main.like_set("ZZZZZZ", main.LikeIn(), **H("a"))) == 404
d = main._store.kv_get("status", sid); d["hidden"] = True; main._store.kv_put("status", sid, d); assert code(main.like_seen(sid, **H("z"))) == 404 and run(main.like_list(**H("a")))["items"] == []
run(main.status_remove(sid, **H("maker"))); run(main.like_list(**H("a"))); assert main._store.kv_get("likes", sid) is None
# Only an app's real name is given to draw with
assert main._like_app({"steps": [{"a": "home"}, {"a": "<img>"}, {}]}) == "" and main._like_app({"steps": STEPS}) == C
page = run(main.privacy()).body; assert "how many phones looked at it" in page
print("a shared task's views and likes: each phone once, views for the maker only, no names")
