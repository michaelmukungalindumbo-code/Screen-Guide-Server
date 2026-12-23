import os, asyncio, json, time, base64
os.environ.update(ADMIN_KEY="k")
import main
main.PAUSED_RULES.add("youtube_road")   # 1.25 has a ready step for these pages (test_v125): off, so the rules below are what is tested
run = asyncio.run

# The owner's phone, 14 Dec, 8:08, "How do I upload content on YouTube" again (v0.150, server 1.18):
# 1. First visit to YouTube's gallery: "Tap your video." with the ring on the "+" (Select more media). The helper's label
#    was the "+" but its words were about his own video; a "+" label went through the picker rule as "past choosing".
#    A replay also showed the rule's own sentence keeping the helper's spot in the picture (the ring on the "+" again).
# 2. After "Tap “Done” to finish choosing your video." in the phone's picker, back on the gallery: "Tap the video you
#    want, or tap + if it is not here." The return was not seen: the + again.


class Msgs:
    def __init__(self, out): self.out = list(out)
    async def create(self, **kw):
        class U: input_tokens = 900; output_tokens = 40
        class B: type = "text"; text = self.out.pop(0)
        class M: content = [B()]; usage = U(); stop_reason = "end_turn"
        return M()
class Client:
    def __init__(self, out): self.messages = Msgs(out)


def ans(say, label=None, x=None, y=None):
    return json.dumps({"label": label, "say": say, "done": False, "x": x, "y": y, "look_for": None})


GOAL = "How do I upload content on YouTube"
TOP = ["Close [tap]", "Upload from gallery [text]", "Videos [tap]", "You've given YouTube access to a select number of photos and videos. [text]",
       "Settings [tap]", "Select more media [tap]"]
TABS = ["Video [selected]", "Short [tap]", "Live [tap]"]
GALLERY = TOP + ["0:37 [tap]", "1:26 [tap]", "0:07 [tap]", "0:06 [tap]", "0:13 [tap]", "0:21 [tap]"] + TABS
PIC = base64.b64encode(b"\xff\xd8\xff\xe0" + b"0" * 200).decode()
CREATE = "Tap “Create” to start uploading your video."


def step(install, out, labels, told, tester="1", image=""):
    main._claude_client = Client([out] * 2)
    b = main.Next(goal=GOAL, labels=list(labels), lang="en", history=list(told), image=image)
    return run(main.next_step(b, x_app_token="tok", x_install_id=install, x_tester=tester))


# 1. The replay: a "+" label with words about their video
r = step("v119a", ans("Tap your video.", "Select more media"), GALLERY, [CREATE])
assert r["label"] is None and r["say"] == "Tap the video you want, or tap + if it is not here.", r
# ...a "+" with words that name it still stands
r = step("v119b", ans("Tap “Select more media” to add your video.", "Select more media"), GALLERY, [CREATE])
assert r["label"] == "Select more media", r
r = step("v119c", ans("Tap + to add a video from your phone.", "Select more media"), GALLERY, [CREATE])
assert r["label"] == "Select more media", r
# ...the rule's own sentence never keeps the helper's spot in the picture
r = step("v119d", ans("Tap the plus to add your video.", None, 0.12, 0.3), GALLERY, [CREATE], image=PIC)
assert r["say"] == "Tap the video you want, or tap + if it is not here." and r["x"] is None and r["y"] is None, r
# ...a spot the rules did not touch stays (a button with no words, on another screen)
r = step("v119e", ans("Tap the arrow at the top.", None, 0.9, 0.05), ["Navigate up [tap]", "Add details [text]"], [CREATE], image=PIC)
assert r["x"] == 0.9, r

# 2. Back on the gallery just after Done in the picker, with its words changed (not counted as the same gallery)
BACK = ["Upload from gallery [text]", "Select more media [tap]", "0:48 [tap]", "0:37 [tap]", "1:26 [tap]", "0:07 [tap]"]
told = [CREATE, "Tap the video you want, or tap + if it is not here.", "Tap the video you want.", "Tap “Done” to finish choosing your video."]
r = step("v119f", ans("Tap the video you want to upload."), BACK, told)
assert r["say"] == "Tap the video you want." and "+" not in r["say"], r
r = step("v119g", ans("Tap “Select more media” to find your videos.", "Select more media"), BACK, told)
assert r["label"] != "Select more media" and "+" not in r["say"], r
# ...not without Done just before (the first visit may offer the +)
r = step("v119h", ans("Tap the video you want to upload."), BACK, [CREATE])
assert r["say"] == "Tap the video you want, or tap + if it is not here.", r

# 3. Staged: before 24 quiet hours, other phones get the step as it was
r = step("v119i", ans("Tap your video.", "Select more media"), GALLERY, [CREATE], tester="")
assert r["label"] == "Select more media", r
for v in set(main.STAGED.values()):
    main._launch["live"][v] = time.time() - 25 * 3600
r = step("v119j", ans("Tap your video.", "Select more media"), GALLERY, [CREATE], tester="")
assert r["label"] is None, r

assert main.STAGED["gallery_words_ring"] == "1.19" and main.STAGED["picker_done_back"] == "1.19" and main.SERVER_VERSION >= "1.19"
print("on a gallery the words and the ring agree; just after Done, the + is not offered again")
