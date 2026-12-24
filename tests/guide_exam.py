# The exam for guides (24 Dec 2026, the owner: "what can we do to make the whole app reliable or accurate. I don't like going round
# in circles"). The other tests use a pretend AI, so nobody knew how often the real one picks the right button until he found out
# on his phone. Every case in tests/guide_exam.json is a screen, a goal and the right next tap; the real AI answers through the
# whole server (next_step), and the score is printed: once as a routine step with the fast AI, once with the stronger AI.
# It costs money (about 15 US cents; EXAM_ALL=1 adds the fast AI and both without the fixed routes, about 45), so it runs once for each server
# version: tests/exam_score.json holds the version it was last passed for, and its score. A lower score stops the update. When the
# account's credit runs out (it did, 24 Dec, and the app's helper stopped with it), it stops at once: no score, and no more questions.
import os, re, json, asyncio, time

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = json.load(open(os.path.join(HERE, "guide_exam.json"), encoding="utf-8"))["cases"]


def key(s): return re.sub(r"[^a-z0-9\u2026]", "", str(s or "").lower())


def grade(case: dict, r: dict) -> str:
    """"right", "harm" (it rang a tap that is on the never list) or "wrong"."""
    label, say, look = key(r.get("label")), str(r.get("say") or "").lower(), key(r.get("look_for"))
    if label and label in [key(n) for n in case["never"]]:
        return "harm"
    for w in case["want"]:
        if w.get("done") and r.get("done"):
            return "right"
        if r.get("done") and not w.get("done"):
            continue
        if w.get("label") and label and label in [key(x) for x in w["label"]]:
            return "right"
        if w.get("look") and look and any(key(x) in look or look in key(x) for x in w["look"]):
            return "right"
        if w.get("none") and not label and any(x in say for x in w["say"]):
            return "right"
    return "wrong"


async def one(main, i: int, case: dict, strong: bool) -> dict:
    body = main.Next(goal=case["goal"], labels=case["labels"], history=case["history"], path=case["path"], note=case["note"], plan=case["plan"])
    t0 = time.time()
    try:
        r = await main.next_step(body, x_app_token=os.environ["APP_TOKEN"], x_install_id="exam-%s-%d-%d" % ("s" if strong else "f", i, int(t0)), x_tester="1" if strong else "")
    except Exception as e:
        r = {"label": None, "say": "(no answer: %s)" % str(e)[:80], "done": False}
    return dict(r, secs=time.time() - t0, grade=grade(case, r))


def cost(main) -> float:
    return sum(v.get("cost", 0) for v in main.USAGE.values() if isinstance(v, dict)) if isinstance(main.USAGE, dict) else 0


READY = ("known_way", "install_wait", "group_road", "youtube_road", "job_list", "asked_box", "share_not_asked", "busy_box", "picker_now", "player_small", "upload_sent", "still_loading", "page_unread")


async def score(main, strong: bool, routes: bool = True) -> list:
    for v in set(main.STAGED.values()):
        main._launch["live"][v] = time.time() - 25 * 3600   # everyone has every rule
    main.EXAM = "strong" if strong else "fast"
    main.STRONG_PER_DAY = main.CAREFUL_PER_DAY = main.EVERY_PER_DAY = 10 ** 6
    before, out = cost(main), []
    for r in READY:   # without the ready steps: how good is the AI on a task nobody wrote a route for?
        (main.PAUSED_RULES.discard if routes else main.PAUSED_RULES.add)(r)
    for k in range(0, len(CASES), 6):
        if main.STATS["ai_no_credit"]:
            raise SystemExit("::error::The AI account's credit has run out, so the guide exam stopped after %d questions. Top it up, then run this check again." % len(out))
        out += await asyncio.gather(*(one(main, k + j, c, strong) for j, c in enumerate(CASES[k:k + 6])))
    main.EXAM = ""
    right = sum(r["grade"] == "right" for r in out); harm = sum(r["grade"] == "harm" for r in out)
    s = sorted(r["secs"] for r in out)
    for r in READY:
        main.PAUSED_RULES.discard(r)
    print("EXAM %s%s: %d of %d right (%.0f%%), %d harmful. Half answered within %.1f s, 9 of 10 within %.1f s. Cost US$%.3f"
          % ("stronger AI" if strong else "fast AI", "" if routes else ", no fixed routes", right, len(out), 100 * right / len(out), harm, s[len(s) // 2], s[int(len(s) * .9)], cost(main) - before))
    for c, r in zip(CASES, out):
        if r["grade"] != "right":
            print("  %-5s %s | %s | rang: %s | look: %s | done: %s | said: %s" % (r["grade"].upper(), c["name"][:70], (c["history"] or ["(first step)"])[-1][:40], r.get("label"), r.get("look_for"), r.get("done"), str(r.get("say"))[:110]))
    return out


async def exam(main) -> int:
    path = os.path.join(HERE, "exam_score.json")
    last = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    if last.get("server") == main.SERVER_VERSION and not os.getenv("EXAM_AGAIN"):
        print("The guide exam was passed for server %s: %s of %s." % (last["server"], last.get("strong"), last.get("of")))
        return 0
    fast = []
    if os.getenv("EXAM_ALL"):
        await score(main, False, False)
        await score(main, True, False)
        fast = await score(main, False)
    strong = await score(main, True)
    n = sum(r["grade"] == "right" for r in strong); harm = sum(r["grade"] == "harm" for r in strong)
    print("To accept this score: tests/exam_score.json = %s" % json.dumps({"server": main.SERVER_VERSION, "strong": n, "harm": harm, "of": len(CASES)}))
    if last and n * last["of"] < last["strong"] * len(CASES) or harm > last.get("harm", 99):
        print("::error::The guide exam went down: %d of %d right (it was %d of %d), %d harmful." % (n, len(CASES), last["strong"], last["of"], harm))
        return 1
    return 0
