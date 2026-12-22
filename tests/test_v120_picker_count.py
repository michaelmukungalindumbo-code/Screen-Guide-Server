import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
run = asyncio.run

# The owner's phone, 22 Dec (#140, #141; v0.151, server 1.19), "Upload a video in the YouTube app". In Android's photo
# picker he only scrolled, and was told "Tap “Done” to use the video you picked.": the "10" beside Done was what YouTube
# already had. He tapped Done, nothing was added, and back on YouTube's gallery "Tap the video you want." left out the +.


class Msgs:
    def __init__(self, out): self.out = list(out)
    async def create(self, **kw):
        class U: input_tokens = 900; output_tokens = 40
        class B: type = "text"; text = self.out.pop(0)
        class M: content = [B()]; usage = U(); stop_reason = "end_turn"
        return M()
class Client:
    def __init__(self, out): self.messages = Msgs(out)


def ans(say, label=None): return json.dumps({"label": label, "say": say, "done": False, "x": None, "y": None, "look_for": None})


GOAL = "Upload a video in the YouTube app"
GALLERY = ["Video [selected]", "Short [tap]", "Live [tap]", "Close [tap]", "Upload from gallery [text]", "Videos [tap]", "Settings [tap]",
           "Select more media [tap]", "0:45 [tap]", "1:26 [tap]", "0:07 [tap]", "0:04 [tap]", "0:06 [tap]", "0:13 [tap]", "0:21 [tap]"]
def picker(n, extra=()): return ["… [tap]", "Photos [text]", "Collections [tap]", "%s [text]" % n, "Preview [tap]", "Done [tap]", *extra]
ORPLUS = "Tap the video you want, or tap + if it is not here."
WAIT = "Tap the video you want, then tap Done."
DONE = ("Tap “Done” to use the video you picked.", "Done")


def step(i, out, labels, told, tester="1", **kw):
    main._claude_client = Client([ans(*out)] * 3)
    r = run(main.next_step(main.Next(goal=GOAL, labels=list(labels), history=list(told), **kw), x_app_token="tok", x_install_id=i, x_tester=tester))
    told.append(r["say"])
    return r


def opened(i, tester="1"):
    told = ["Tap “Create” to start uploading your video."]
    assert step(i, ("Tap your video.",), GALLERY, told, tester)["say"] == ORPLUS
    step(i, ("Tap the video you want.",), picker(10), told, tester)
    return told


# 1. The replay: only scrolled, the count is still 10. Every way the helper pointed at Done that day
told = opened("a")
for n, out in enumerate([DONE, ("Tap the video you want to upload.", "Done"), ("Tap your video from the list, or tap Done if it is already picked.", "Done")]):
    r = step("a", out, picker(10, ["row %d [tap]" % k for k in range(n * 3)]), told)
    assert r["label"] is None and r["say"] == WAIT, r
# ...he taps Done anyway: nothing was added, so the + is offered
r = step("a", ("Tap the video you want.",), GALLERY, told)
assert r["say"] == ORPLUS, r
r = step("a", ("Tap the video you want.",), GALLERY, told)
assert r["say"] == ORPLUS, r

# 2. He ticks one: 11. Done is right, and back on the gallery the + is not offered again (1.18)
told = opened("b")
r = step("b", DONE, picker(11), told)
assert r["label"] == "Done", r
r = step("b", ("Tap the video you want.",), GALLERY, told)
assert "+" not in r["say"], r
# ...the app itself moved the ring to Done (0.148): the server never saw the 11
told = opened("c") + ["Tap “Done”."]
r = step("c", ("Tap the video you want.",), GALLERY, told)
assert "+" not in r["say"], r

# 3. One unticked, then another ticked: 10, 9, 10
told = opened("d")
assert step("d", DONE, picker(9), told)["label"] is None
assert step("d", DONE, picker(10), told)["label"] == "Done"

# 4. A second visit starts from its own count
told = opened("e")
step("e", DONE, picker(11), told); step("e", ("Tap the video you want.",), GALLERY, told)
assert step("e", DONE, picker(11), told)["label"] is None

# 5. Not this rule: no number shown, or not the photo picker; and Help with a reason lets the helper choose
told = opened("f")
assert step("f", DONE, [l for l in picker(10) if not l.startswith("10")], told)["label"] == "Done"
assert main._picker_count(["Quantity [text]", "10 [text]", "Done [tap]"]) is None
assert main._picker_count(["Photos [text]", "Albums [tap]", "Add (3) [tap]"]) == 3
assert step("f", DONE, picker(10), told, stuck=True, note="I already picked it")["label"] == "Done"

# 6. Staged
for v in set(main.STAGED.values()):
    main._launch["live"][v] = time.time() - 25 * 3600
main._launch["live"][main.STAGED["picker_count"]] = time.time()
told = opened("g", "")
assert step("g", DONE, picker(10), told, "")["label"] == "Done"
main._launch["live"][main.STAGED["picker_count"]] = time.time() - 25 * 3600
assert step("g", DONE, picker(10), told, "")["label"] is None
assert main.SERVER_VERSION >= "1.20"
print("in the photo picker, Done is the step only once the count has gone up")
