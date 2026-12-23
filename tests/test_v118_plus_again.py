import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
main.PAUSED_RULES.add("youtube_road")   # 1.25 has a ready step for these pages (test_v125): off, so the rules below are what is tested
run = asyncio.run

# The owner's phone, 14 Dec, "How do I upload content on YouTube" (v0.150, server 1.17). All went well up to the end:
# Minimize, Create, YouTube's gallery ("Tap the video you want, or tap + if it is not here."), he tapped + ("Select more
# media"), Android's photo picker ("Tap the video you want.", then "Tap “Done”.", rung once the count went from 10 to
# 11), Done. Back on YouTube's gallery, with his new video in it, the guide said "Almost there: Tap “Select more media” to
# find your videos." and rang the + again: round and round. The helper pointed at the "+" itself, and the picker rule lets
# any button that is not a video through ("the helper is past choosing"), even the "+" they have just come back from.
# Once they have been through the "+" (or just tapped Done in a picker), the "+" is not offered again: their video is.


class Msgs:
    def __init__(self, out): self.out = list(out)
    async def create(self, **kw):
        class U: input_tokens = 900; output_tokens = 40
        class B: type = "text"; text = self.out.pop(0)
        class M: content = [B()]; usage = U(); stop_reason = "end_turn"
        return M()
class Client:
    def __init__(self, out): self.messages = Msgs(out)


def ans(say, label=None):
    return json.dumps({"label": label, "say": say, "done": False, "x": None, "y": None, "look_for": None})


GOAL = "How do I upload content on YouTube"
TOP = ["Close [tap]", "Upload from gallery [text]", "Videos [tap]", "You've given YouTube access to a select number of photos and videos. [text]",
       "Settings [tap]", "Select more media [tap]"]
TABS = ["Video [selected]", "Short [tap]", "Live [tap]"]
GALLERY1 = TOP + ["0:45 [tap]", "0:07 [tap]", "0:04 [tap]", "0:13 [tap]", "0:21 [tap]", "0:09 [tap]"] + TABS
PICKER1 = ["Photos [selected]", "Collections [tap]", "00:37 [tap]", "00:43 [tap]", "10 [text]", "Preview [tap]", "Done [tap]"]
PICKER2 = [w if w != "10 [text]" else "11 [text]" for w in PICKER1]
GALLERY2 = TOP + ["0:37 [tap]", "1:26 [tap]", "0:07 [tap]", "0:06 [tap]", "0:13 [tap]", "0:21 [tap]"] + TABS


def step(install, out, labels, told, tester="1"):
    main._claude_client = Client([ans(*out)] * 2)
    b = main.Next(goal=GOAL, labels=list(labels), lang="en", history=list(told))
    return run(main.next_step(b, x_app_token="tok", x_install_id=install, x_tester=tester))


def replay(install, last, tester="1", end=GALLERY2):
    told = ["Tap “YouTube”.", "Tap the Minimize arrow to make the video small.", "Tap “Create” to start a new video."]
    r = step(install, ("Tap a video to upload it.",), GALLERY1, told, tester); told.append(r["say"])
    assert r["say"] == "Tap the video you want, or tap + if it is not here.", r
    r = step(install, ("Tap the video you want.",), PICKER1, told, tester); told.append(r["say"])
    r = step(install, ("Tap “Done”.", "Done"), PICKER2, told, tester); told.append(r["say"])
    assert r["label"] == "Done", r
    return step(install, last, end, told, tester)


# 1. The replay: the helper points at the "+" again
r = replay("v118a", ("Tap “Select more media” to find your videos.", "Select more media"))
assert r["label"] != "Select more media" and "Select more media" not in r["say"] and "+" not in r["say"], r
assert r["say"] == "Tap the video you want.", r
# ...or names it in words only
r = replay("v118b", ("Tap “Select more media” to find your videos.", None))
assert "Select more media" not in r["say"], r
# 2. A way forward still stands (Next, after the video was chosen), and so does the helper's own choosing step
r = replay("v118c", ("Tap “Next” to go on.", "Next"), end=GALLERY2 + ["Next [tap]"])   # a video chosen: Next shows
assert r["label"] == "Next", r
# 3. The first time on the gallery, the "+" may still be offered (nothing was added yet)
main._claude_client = Client([ans("Tap “Select more media” to find your videos.", "Select more media")] * 2)
r = run(main.next_step(main.Next(goal=GOAL, labels=GALLERY1, lang="en", history=["Tap “Create” to start a new video."]),
                       x_app_token="tok", x_install_id="v118d", x_tester="1"))
assert r["label"] == "Select more media", r

# 4. Staged: before 24 quiet hours, other phones get the step as it was
r = replay("v118e", ("Tap “Select more media” to find your videos.", "Select more media"), tester="")
assert r["label"] == "Select more media", r
for v in set(main.STAGED.values()):   # as on Render: every earlier rule (after_plus…) has long been on for everyone
    main._launch["live"][v] = time.time() - 25 * 3600
r = replay("v118f", ("Tap “Select more media” to find your videos.", "Select more media"), tester="")
assert r["say"] == "Tap the video you want.", r

assert main.STAGED["plus_not_again"] == "1.18" and main.SERVER_VERSION >= "1.18"
print("back from the +, the + is not offered again: their video is")
