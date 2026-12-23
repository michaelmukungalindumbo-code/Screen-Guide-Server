import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
main.PAUSED_RULES.add("youtube_road")   # 1.25 has a ready step for these pages (test_v125): off, so the rules below are what is tested
run = asyncio.run

# The owner's phone, 23 Dec (#147, #148, #149; v0.153, server 1.23), "How to upload content on YouTube": the first upload that
# went all the way. On the way: 28 seconds for step 1, and then a "plus button" that page does not have; "Tap Close" while the
# gallery was still opening; and after Upload Short, "Tap You to check", then "Done!" with the upload at 0%.


class Msgs:
    def __init__(self, out, slow=()): self.out, self.asked, self.slow, self.models = list(out), 0, list(slow), []
    async def create(self, **kw):
        n = self.asked; self.asked += 1; self.models.append(kw["model"])
        text = self.out[min(n, len(self.out) - 1)]
        if n < len(self.slow): await asyncio.sleep(self.slow[n])
        if isinstance(text, Exception): raise text
        class U: input_tokens = 900; output_tokens = 40
        class B: type = "text"
        B.text = text
        class M: content = [B()]; usage = U(); stop_reason = "end_turn"
        return M()
class Client:
    def __init__(self, *a): self.messages = Msgs(*a)


def ans(say, label=None): return json.dumps({"label": label, "say": say, "done": False, "x": None, "y": None, "look_for": None})


GOAL = "Upload a video in the YouTube app"
PLAYER = ["Video player [text]", "Minimize [tap]", "Autoplay [switch off]", "More options [tap]", "Captions [switch off]", "Play video [tap]", "Next video [tap]",
          "Enter fullscreen [tap]", "All [selected]", "Related [tap]", "row [tap]", "3:55 [tap]", "row 2 [tap]", "1:22:05 [tap]", "52:35 [tap]", "row 3 [text]"]
OPENING = ["Video [selected]", "Short [tap]", "Live [tap]", "Close [tap]", "Settings [tap]"]
GALLERY = ["Video [selected]", "Short [tap]", "Live [tap]", "Close [tap]", "Upload from gallery [text]", "Videos [tap]", "Settings [tap]",
           "Select more media [tap]", "0:45 [tap]", "1:26 [tap]", "0:07 [tap]", "0:04 [tap]", "0:06 [tap]"]
CHANNEL = ["row [tap]", "row [text]", "row 2 [tap]", "Home [selected]", "Shorts [tap]", "Create [tap]", "You [tap]", "row 3 [tap]", "Navigate up [tap]"]


def step(i, out, labels, told, tester="1", goal=GOAL, slow=(), **kw):
    main._claude_client = c = Client([o if isinstance(o, Exception) else ans(*o) for o in (out if isinstance(out, list) else [out])], slow)
    r = run(main.next_step(main.Next(goal=goal, labels=list(labels), history=list(told), **kw), x_app_token="tok", x_install_id=i, x_tester=tester))
    r["asked"], r["models"] = c.messages.asked, c.messages.models
    return r
def problems(i): return [(p["kind"], p["step"]) for p in main._sessions[i]["problems"]]


# 1. YouTube opened on a playing video: the arrow, at once, with its ring, and no AI
WRONG = ("Tap the plus button at the bottom of the screen, or open the Create menu.",)
r = step("a", WRONG, PLAYER, ["Tap “YouTube”."])
assert r["label"] == "Minimize" and r["say"] == "Tap the down arrow to make the video small." and r["asked"] == 0, r
assert len(r["say"].split()) <= 12   # the app shows 12 words beside a ring
r = step("a", WRONG, PLAYER[:10] + ["other [tap]", "12:17 [tap]"], ["Tap “YouTube”.", r["say"]], note="They scrolled the list.")
assert r["label"] == "Minimize" and r["asked"] == 0, r
# it did not help, or they skipped it, or pressed Help: the AI looks
r = step("a", ('Tap "Minimize" to make it small.', "Minimize"), PLAYER, ["Tap “YouTube”.", main._SMALLER_SAY])
assert r["asked"] >= 1 and r["say"] == main._SMALLER_SAY, r   # in the same plain words: no "Minimize" shows on the screen
assert step("a2", WRONG, PLAYER, ["Tap “YouTube”."], stuck=True, note="I can't see it")["asked"] >= 1
# not when it is about that video, or about nothing to make
for g in ("Post a comment on a YouTube video", "Save this video to a playlist", "Find new music on YouTube", "Turn on captions"):
    assert step("a3" + g[:6], ("Scroll down to see more.",), PLAYER, ["Tap “YouTube”."], goal=g)["asked"] >= 1, g
# with a playlist open under the video (the screen of test_v117), too
MIX = ["Minimize [tap]", "Cast [tap]", "Previous video [tap]", "Play video [tap]", "2:30 / 3:58 [text]", "Mixes are playlists YouTube makes for you [text]",
       "Close [tap]", "Loop playlist [tap]", "3:57 [text]", "Action menu [tap]", "3:42 [text]"]
r = step("a5", ("Tap “Close” to close the playlist.", "Close"), MIX, ["Tap “YouTube”."], goal="How do I upload content on YouTube")
assert r["label"] == "Minimize" and r["asked"] == 0, r
# not when the bottom bar shows
assert step("a4", ("Tap “Create”.", "Create"), PLAYER + ["Create [tap]", "Home [tap]"], ["Tap “YouTube”."])["label"] == "Create"

# 2. The gallery is still opening: wait, never Close
CLOSE = ("Tap “Close” to close this menu and go back to the plus button.", "Close")
r = step("b", CLOSE, OPENING, ["Tap “YouTube”.", "Tap “Create” to start your upload."])
assert r["label"] is None and r["say"] == "One moment. Your videos are still loading." and not r["done"], r
assert problems("b") == [], problems("b")   # no red flash
r = step("b", CLOSE, OPENING, ["Tap “YouTube”.", "Tap “Create” to start your upload.", r["say"]], note="They waited. Look at the screen again.")
assert r["label"] is None and r["say"] == "One moment. Your videos are still loading.", r   # the phone looks again after 4 seconds
r = step("b", ("Tap your video.",), GALLERY, ["Tap “Create” to start your upload.", r["say"]])
assert r["say"] == "Tap the video you want, or tap + if it is not here.", r
# they want to get out, asked for help, or the page is full: Close can be right
assert step("b2", CLOSE, OPENING, ["Tap “Create”."], goal="Close this menu")["label"] == "Close"
assert step("b3", CLOSE, OPENING, ["Tap “Create”."], stuck=True, note="wrong place")["label"] == "Close"
assert step("b4", ("Tap “Close” to leave this page.", "Close"), ["Close [tap]"] + ["w%d [tap]" % i for i in range(12)], ["Tap “Create”."])["label"] == "Close"

# 3. After Upload Short: it is on its way. No detour, and no "Done!" at 0%
TOLD = ["Tap “Next” to go on with your video.", "Tap the big white button that says \"Upload Short\". Almost done!"]
r = step("c", ("Tap “You” to check that your video is there.", "You"), CHANNEL, TOLD)
assert r["done"] and r["label"] is None and r["say"] == "Your video is uploading. Keep your internet on until it is finished.", r
r = step("c2", ("Wait.",), CHANNEL + ["Uploading 0% [text]", "Processing will begin shortly [text]"], ["Tap “x”."])
assert r["done"] and r["say"] == main._UPLOADING_NOW, r
# not before the button, not when it is stuck, and not on the upload pages themselves
assert not step("c3", ("Tap “Create” to start your upload.", "Create"), CHANNEL, ["Tap “YouTube”."])["done"]
assert not step("c4", ("Tap “Try again”.", "Try again"), CHANNEL + ["Upload failed [text]", "Try again [tap]"], TOLD)["done"]
assert not step("c5", ("Tap “Upload Short”.", "Upload Short"), ["Add details [text]", "Upload Short [tap]", "Visibility [tap]"], TOLD)["done"]
# a finished upload still says so
r = step("c6", ("x",), ["1 upload complete [text]", "Home [tap]"], TOLD)
assert r["done"] and r["say"] == main._DONE_SAY["en"], r

# 4. A slow AI: a second one is asked, and the first good answer is used
main.SECOND_AI_AFTER, main.SECOND_AI_AFTER_FAST = 0.2, 0.2
SEARCH = ["Search [tap]", "Library [tap]", "Files [tap]", "Help [tap]"]
def slow(i, out, waits, **kw):
    t = time.time(); r = step(i, out, SEARCH, kw.pop("told", []), goal="Find a file", slow=waits, **kw); return r, time.time() - t
r, took = slow("d", [("Tap “Library”.", "Library"), ("Tap “Search”.", "Search")], [5, 0])
assert r["label"] == "Search" and took < 2 and r["asked"] == 2, (r, took)
assert r["models"][0] == main.STRONG_MODEL and r["models"][1] != main.STRONG_MODEL, r["models"]   # the careful one first, then the fast one
r, took = slow("d2", [("Tap “Library”.", "Library"), ("Tap “Search”.", "Search")], [0.5, 3])
assert r["label"] == "Library" and took < 2, (r, took)   # the first one was only a little late: its answer
r, took = slow("d3", [("Tap “Library”.", "Library")], [0])
assert r["label"] == "Library" and r["asked"] == 1, r    # quick: only one is asked
r, took = slow("d4", [("Tap “Library”.", "Library"), RuntimeError("down")], [0.6, 0])
assert r["label"] == "Library", r   # the second one failed: the first is still waited for
assert main.STATS["second_ai_asked"] >= 3 and main.STATS["second_ai_first"] == 1, dict(main.STATS)
assert "second one was asked" in main._slow_where({"ai_calls": 2, "again": ["the first AI was slow, so a second one was asked too"], "secs": 12})

# 5. Staged
for v in set(main.STAGED.values()):
    main._launch["live"][v] = time.time() - 25 * 3600
main._launch["live"]["1.24"] = time.time()
assert step("e", WRONG, PLAYER, ["Tap “YouTube”."], "")["asked"] >= 1
assert step("e2", CLOSE, OPENING, ["Tap “Create”."], "")["label"] == "Close"
main._launch["live"]["1.24"] = time.time() - 25 * 3600
assert step("e3", WRONG, PLAYER, ["Tap “YouTube”."], "")["asked"] == 0
assert main.SERVER_VERSION >= "1.24"
print("uploading on YouTube: at once past a playing video, no Close while loading, and an honest end")
