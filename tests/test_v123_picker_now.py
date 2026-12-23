import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
main.PAUSED_RULES.add("youtube_road")   # 1.25 has a ready step for these pages (test_v125): off, so the rules below are what is tested
run = asyncio.run

# The owner's phone, 23 Dec (v0.153, server 1.21), "How to upload content on YouTube". In Android's photo picker he only
# scrolled, looking for his video. Every scroll asked the (stronger) AI again, the same words came back, and the watcher
# flashed red: "Same instruction three times". He left with nothing ticked, and the + was rightly offered again: red again.


class Msgs:
    def __init__(self, out): self.out, self.asked = list(out), 0
    async def create(self, **kw):
        self.asked += 1
        class U: input_tokens = 900; output_tokens = 40
        class B: type = "text"; text = self.out.pop(0)
        class M: content = [B()]; usage = U(); stop_reason = "end_turn"
        return M()
class Client:
    def __init__(self, out): self.messages = Msgs(out)


def ans(say, label=None): return json.dumps({"label": label, "say": say, "done": False, "x": None, "y": None, "look_for": None})


GOAL = "How to upload content on YouTube"
HOME = ["Home [selected]", "Shorts [tap]", "Create [tap]", "You [tap]", "Notifications [tap]", "Search [tap]", "Subs [tap]", "Music [tap]"]
GALLERY = ["Close [tap]", "Upload from gallery [text]", "Videos [tap]", "Settings [tap]", "Select more media [tap]", "0:45 [tap]", "1:26 [tap]",
           "0:07 [tap]", "0:04 [tap]", "0:06 [tap]", "0:13 [tap]", "0:21 [tap]", "0:09 [tap]", "Video [selected]", "Short [tap]", "Live [tap]"]
def picker(n, k=0, done="Done"):
    return ["… [tap]", "Photos [text]", "Collections [tap]", *["row %d [tap]" % i for i in range(k, k + 9)], "%s [text]" % n, "Preview [tap]", done + " [tap]"]
ORPLUS = "Tap the video you want, or tap + if it is not here."
WAIT = "Tap the video you want, then tap Done."


def step(i, out, labels, told, tester="1", goal=GOAL, **kw):
    main._claude_client = c = Client([ans(*out)] * 3)
    r = run(main.next_step(main.Next(goal=goal, labels=list(labels), history=list(told), **kw), x_app_token="tok", x_install_id=i, x_tester=tester))
    told.append(r["say"]); r["asked"] = c.messages.asked
    return r


def opened(i, tester="1", goal=GOAL):
    told = ["Tap “YouTube”."]
    step(i, ("Tap “Create” to start uploading your video.", "Create"), HOME, told, tester, goal, tapped=True)
    assert step(i, ("Tap your video.",), GALLERY, told, tester, goal, tapped=True)["say"] == ORPLUS
    return told
def problems(i): return [(p["kind"], p["step"]) for p in main._sessions[i]["problems"]]


# 1. The replay: into the picker, five looks at the list, out again with nothing ticked
told = opened("a")
for k in range(5):
    r = step("a", ("Tap the video you want.",), picker(10, k * 6), told, note="They scrolled the list." if k else "")
    assert r["say"] == WAIT and r["label"] is None and r["asked"] == 0, (k, r)   # at once, and no AI
    assert r["watch"] == 0, (k, problems("a"))   # no red flash
r = step("a", ("Tap the video you want.",), GALLERY, told)
assert r["say"] == ORPLUS and r["asked"] >= 1, r
assert problems("a") == [] and r["watch"] == 0, problems("a")

# 2. He ticks one: Done is the step, with the ring, and the AI is asked as before
told = opened("b")
step("b", ("Tap the video you want.",), picker(10), told)
r = step("b", ("Tap “Done” to use the video you picked.", "Done"), picker(11, 6), told)
assert r["label"] == "Done" and r["asked"] >= 1, r
# ...and scrolling on after that does not take Done away
r = step("b", ("Tap “Done” to use the video you picked.", "Done"), picker(11, 12), told, note="They scrolled the list.")
assert r["label"] == "Done", r

# 3. The button's own word on this phone
told = opened("c")
assert step("c", ("Tap the video you want.",), picker(10, 0, "Add (10)")[:-3] + ["Add (10) [tap]"], told)["say"] == "Tap the video you want, then tap Add."

# 4. Help, and ▶ (skip), still ask the AI; going round in circles is still seen elsewhere
told = opened("d")
step("d", ("Tap the video you want.",), picker(10), told)
assert step("d", ("Your videos show how long they are. Tap one.",), picker(10), told, stuck=True, note="I don't understand")["asked"] >= 1
assert step("d", ("Tap “Collections” to find it.", "Collections"), picker(10), told, note="They tapped Skip on “x”")["asked"] >= 1
told = ["Tap “More”."]
for _ in range(3): step("e", ("Tap “More”.", "More"), ["More [tap]", "Help [tap]", "About [tap]"], told, goal="Change my name", tapped=True)
assert any(k in ("loop", "repeat", "circles") for k, _ in problems("e")), problems("e")

# 5. A photo goal, and one that says neither
told = opened("f", goal=GOAL)
assert step("f2", ("x",), picker(10), ["Tap the photo you want."], goal="Change my WhatsApp profile picture")["say"] == "Tap the photo you want, then tap Done."
assert step("f3", ("x",), picker(10), ["Tap the photo you want."], goal="Send something to my sister")["say"] == "Tap the photo or video you want, then tap Done."
# not told to choose: the AI decides, as before
assert step("f4", ("Tap “Collections”.", "Collections"), picker(10), ["Tap “Browse”."], goal="Open my albums")["asked"] >= 1

# 6. Staged: users' phones get it 24 quiet hours later
for v in set(main.STAGED.values()):
    main._launch["live"][v] = time.time() - 25 * 3600
main._launch["live"][main.STAGED["picker_now"]] = time.time()
told = opened("g", "")
assert step("g", ("Tap the video you want.",), picker(10), told, "")["asked"] >= 1
main._launch["live"][main.STAGED["picker_now"]] = time.time() - 25 * 3600
assert step("g", ("Tap the video you want.",), picker(10, 6), told, "")["asked"] == 0
assert main.SERVER_VERSION >= "1.23"
print("scrolling in the photo picker: the same words at once, no AI, no false alarm")
