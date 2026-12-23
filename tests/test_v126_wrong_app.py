import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
run = asyncio.run
Q = lambda w: "\u201c%s\u201d" % w

# The owner's phone, 23 Dec (#154 to #157, and two recordings): a dictionary had opened instead of his past papers app, and the
# helper kept him inside it; and a guide that ended rightly on "Backup complete" was reported as ended too early.


class Msgs:
    def __init__(self, out): self.out = list(out)
    async def create(self, **kw):
        class U: input_tokens = 900; output_tokens = 40
        class B: type = "text"; text = self.out.pop(0) if len(self.out) > 1 else self.out[0]
        class M: content = [B()]; usage = U(); stop_reason = "end_turn"
        return M()
class Client:
    def __init__(self, out): self.messages = Msgs(out)


def ans(say, label=None, done=False, x=None, y=None): return json.dumps({"label": label, "say": say, "done": done, "x": x, "y": y, "look_for": None})


LIST = ["Word of the day [tap]", "History [tap]", "Bookmarks [tap]", "Index of words [tap]", "Random word [tap]", "Enter the word to search for [typing]"]
MENU = ["History [tap]", "Bookmarks [tap]", "Notes [tap]", "Settings [tap]", "Help [tap]", "Exit [tap]", "Search [tap]"]
GOAL = "How to use the past papers app"
BACK = "This is a dictionary app, not the past papers app. Tap the arrow to go back."


def step(i, say, label=None, labels=LIST, history=(), path=("English",), tester="1", stuck=False, goal=GOAL, lang="en", **kw):
    main._claude_client = Client([ans(say, label, **kw)] * 4)
    return run(main.next_step(main.Next(goal=goal, labels=list(labels), history=list(history), path=list(path), stuck=stuck, lang=lang),
                              x_app_token="tok", x_install_id=i, x_tester=tester))


# 1. The replay: never the arrow inside the wrong app
r = step("a", BACK, stuck=True)
assert r["label"] is None and r["x"] is None and "arrow" not in r["say"] and "home screen" in r["say"], r
assert r["say"].startswith("This is a dictionary app, not the past papers app. "), r
# 2. Still in it: not "Tap Search, then type the app's name", nor "Type Pap"
r = step("a", "Tap %s, then type the app\u2019s name." % Q("Search"), "Search", MENU, [BACK])
assert r["label"] is None and "still the wrong app" in r["say"] and "home screen" in r["say"], r
r = step("a", "Type Pap in the search box.", None, LIST, [BACK, "x"])
assert "home screen" in r["say"], r
# 3. Twice at most (the helper may have been wrong about the app), and Help asks anew
r = step("a", "Tap %s." % Q("Bookmarks"), "Bookmarks", LIST, [BACK, "x", "y"])
assert r["label"] == "Bookmarks", r
step("b", BACK); r = step("b", "Tap %s." % Q("Bookmarks"), "Bookmarks", stuck=True)
assert r["label"] == "Bookmarks", r
# 4. On the home screen, and in another app, the steps go on
step("c", BACK); r = step("c", "Tap %s." % Q("Past Papers ZM"), "Past Papers ZM", ["Drive [tap]", "Past Papers ZM [tap]"], [BACK], ("English", "Home screen"))
assert r["label"] == "Past Papers ZM", r
r = step("c", "Tap %s." % Q("Search"), "Search", ["Search [tap]", "Grade 12 [tap]"], [BACK], ("English", "Home screen", "Past Papers ZM"))
assert r["label"] == "Search", r
# 5. Only words about a wrong app
for t in ("This is not the Upload button. Tap the arrow to go back.", "Tap the back arrow.", "You do not need the YouTube app. Tap %s." % Q("Home"),
          "This is the Drive app. Tap %s." % Q("Home"), "The app is not installed. Tap the arrow to go back."):
    assert main._wrong_app_say(t) == "", t
for t in (BACK, "This is a dictionary, not the past papers app. Tap the arrow to go back.", "You are in the wrong app. Go back.",
          "You are still inside a dictionary app. Swipe up from the bottom edge to go to your home screen."):
    assert "home screen" in main._wrong_app_say(t), t
# 6. Staged
for v in set(main.STAGED.values()):
    main._launch["live"][v] = time.time() - 25 * 3600
main._launch["live"]["1.26"] = time.time()
assert "arrow" in step("d", BACK, tester="")["say"]
main._launch["live"]["1.26"] = time.time() - 25 * 3600
assert "arrow" not in step("e", BACK, tester="")["say"]

# 7. Backup was on before anything was tapped in Photos; after his own taps, as before
PHOTOS = ["Backup complete [tap]", "Create [tap]", "Notifications [tap]", "Photos [selected]", "Collections [tap]"]
r = step("f", "Tap your profile picture.", None, PHOTOS, ["Tap %s." % Q("Photos")], ("Photos",), goal="Turn on backup in the Photos app")
assert r["done"] and r["say"] == main._BACKUP_ALREADY_SAY, r
on = ["Backup is on [switch on]", "Backup settings [text]", "Navigate up [tap]"]
r = step("g", "Done.", None, on, ["Tap %s." % Q("Photos"), "Tap your profile picture.", "Tap %s." % Q("Photos settings"), "Tap %s." % Q("Backup")], ("Photos",),
         goal="Turn on backup in the Photos app")
assert r["done"] and r["say"] == main._BACKED_UP_SAY, r

# 8. The review: an ending the screen proved is not "too early"; other findings, and other endings, stay
early = {"step": 1, "kind": "review", "title": "Finished before backup was turned on", "what": "The guide said backup is on, but the screen only shows a Backup complete item.", "fix": "x"}
proved = [{"n": 1, "ended_by": "the screen said the backup is complete"}]
assert main._false_early(early, proved) and main._false_early(dict(early, title="Ended too early"), proved)
assert not main._false_early(early, [{"n": 1}]) and not main._false_early(early, [{"n": 1, "ended_by": "after the upload button it said to start a new one"}])
assert not main._false_early(dict(early, title="Words too hard", what="The step used a long word."), proved)


async def review(*a, **kw): return "m", {"problems": [early, dict(early, title="Words too hard for a first-time user", what="Long words.")]}
main._ai_json, keep = review, main._ai_json
s = {"goal": "Turn on backup in the Photos app", "problems": [], "steps": [dict(proved[0], screen=["Backup complete [tap]"], say=main._BACKED_UP_SAY, label=None)]}
assert [c["title"] for c in run(main._watch_review_cards(s))] == ["Words too hard for a first-time user"]
main._ai_json = keep
assert "Backup complete" in main.REVIEW_SYSTEM and "1.5 seconds" in main.REVIEW_SYSTEM

# 9. #154: the next report shows how Photos writes the profile picture's name, never the name itself
assert main._held_shape("signed in as Michael person@example.com account and settings") == "signed in as … account and settings"
main._sessions.clear()
main._claude_client = Client([ans("Tap your profile picture.")] * 3)
run(main.next_step(main.Next(goal="Turn on backup in the Photos app", labels=["Search [tap]"] + PHOTOS[1:], history=["Tap Photos."], held=["Backup … Someone x@y.z account and settings"]),
                   x_app_token="tok", x_install_id="h", x_tester="1"))
st = main._sessions["h"]["steps"][-1]
assert st["left_out"] == ["backup … account and settings"], st
title, body = main._watch_issue(dict(main._sessions["h"], problems=[]), {"title": "t", "what": "w", "fix": "f", "step": 1})
assert "shape only): backup … account and settings" in body and "Someone" not in body and "y.z" not in body
st["again"] = ["the screen picture was black", "x"]
assert "| asked again because the screen picture was black, then x" in main._watch_issue(dict(main._sessions["h"], problems=[]), {"title": "t", "what": "w", "fix": "f", "step": 1})[1]

# 10. A guide shared with a link keeps where each step was taught
raw = [{"m": ["Drive"], "s": {"en": "Tap Drive."}, "a": "home"}, {"m": ["Search"], "s": {"en": "Tap Search."}, "a": "com.google.android.apps.docs"},
       {"m": ["Next"], "s": {"en": "Tap Next."}, "a": "not a package!", "i": True}]
class Store:
    d = {}
    def kv_get(self, k, c): return self.d.get((k, c))
    def kv_put(self, k, c, v): self.d[(k, c)] = v
main._store = Store()
code = run(main.share_guide(main.ShareIn(title="Scan a document", steps=raw), x_app_token="tok", x_install_id="s"))["code"]
got = run(main.get_shared(code, x_app_token="tok", x_install_id="t"))["steps"]
assert [x.get("a") for x in got] == ["home", "com.google.android.apps.docs", None] and got[2]["i"] is True, got
assert main.SERVER_VERSION >= "1.26"
print("the wrong app is left by the home screen; a proved ending is no problem")
