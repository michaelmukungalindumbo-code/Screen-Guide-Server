import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k", GITHUB_TOKEN="ghp_test")
import main
run = asyncio.run

# The owner's phone, 23 Dec 13:54 (v0.158, server 1.24), "How to upload content on YouTube". The upload went through without Help,
# but on the way YouTube's editor, before its Next had come up, got "Tap Exit editor to leave the video editor and go", and then
# "Tap Continue to leave the editor and delete your edits": back to the start. After that, "Still looking" for 18 seconds.
# And the reports he allowed never arrived: 3 had gone out that night, which was the day's limit.


class Msgs:
    def __init__(self, out, slow=()): self.out, self.asked, self.slow = list(out), 0, list(slow)
    async def create(self, **kw):
        n = self.asked; self.asked += 1
        t = self.out[min(n, len(self.out) - 1)]
        if n < len(self.slow): await asyncio.sleep(self.slow[n])
        class U: input_tokens = 900; output_tokens = 40
        class B: type = "text"
        B.text = t
        class M: content = [B()]; usage = U(); stop_reason = "end_turn"
        return M()
class Client:
    def __init__(self, *a): self.messages = Msgs(*a)


def ans(say, label=None, done=False): return json.dumps({"label": label, "say": say, "done": done, "x": None, "y": None, "look_for": None})


GOAL = "How to upload content on YouTube"
HOME = ["Home [selected]", "Shorts [tap]", "Create [tap]", "You [tap]", "Notifications [tap]", "Search [tap]", "row [tap]", "row 2 [tap]"]
OPENING = ["Video [selected]", "Short [tap]", "Live [tap]", "Close [tap]", "Settings [tap]"]
TOP = ["Close [tap]", "Upload from gallery [text]", "Videos [tap]", "Settings [tap]", "Select more media [tap]"]
TABS = ["Video [selected]", "Short [tap]", "Live [tap]"]
GAL1 = TOP + ["0:45 [tap]", "1:26 [tap]", "0:07 [tap]", "0:04 [tap]", "0:06 [tap]", "0:13 [tap]", "0:21 [tap]"] + TABS
GAL2 = TOP + ["0:15 [tap]", "0:45 [tap]", "1:26 [tap]", "0:07 [tap]", "0:04 [tap]", "0:06 [tap]", "0:13 [tap]", "0:21 [tap]"] + TABS
PICK = ["Photos [text]", "Collections [tap]"] + ["row %d [tap]" % i for i in range(9)]
EDIT0 = ["Exit editor [tap]", "Add sound [tap]", "Volume [tap]", "Text [tap]", "Effects [tap]", "Filters [tap]", "Stickers [tap]", "Captions [tap]", "More [tap]", "Edit [tap]"]
EDIT1 = EDIT0 + ["Next [tap]"]
ASK = ["Delete edits? [text]", "If you continue, your edits will be deleted. [text]", "Cancel [tap]", "Continue [tap]"]
DETAILS = ["Navigate up [tap]", "Add details [text]", "Caption your Short [text]", "Visibility [text]", "Unlisted [text]", "Select audience [tap]", "Show more [tap]", "Upload Short [tap]"]
CHANNEL = ["Home [tap]", "Shorts [tap]", "Create [tap]", "You [selected]", "Navigate up [tap]", "Analytics [tap]"]
WRONG = ("Tap “Exit editor” to leave the video editor and go back to the gallery.", "Exit editor")


def step(i, out, labels, told, tester="1", goal=GOAL, slow=(), **kw):
    main._claude_client = c = Client([ans(*o) for o in (out if isinstance(out, list) else [out])], slow)
    r = run(main.next_step(main.Next(goal=goal, labels=list(labels), history=list(told), **kw), x_app_token="tok", x_install_id=i, x_tester=tester))
    told.append(r["say"]); r["asked"] = c.messages.asked
    return r
def problems(i): return [(p["kind"], p["step"]) for p in main._sessions[i]["problems"]]


# 1. The whole upload, page by page: right, at once, with no AI and no red flash. Whatever the AI would have said is wrong here.
told = ["Tap “YouTube”."]
road = [(HOME, "Create", "Tap “Create” to start your upload."), (OPENING, None, "One moment. Your videos are still loading."),
        (GAL1, None, "Tap the video you want, or tap + if it is not here."), (PICK + ["10 [text]", "Preview [tap]", "Done [tap]"], None, "Tap the video you want, then tap Done.")]
for labels, label, say in road:
    r = step("a", WRONG, labels, told, tapped=label is None and labels is OPENING)
    assert (r["label"], r["say"], r["asked"], r["done"]) == (label, say, 0, False), (say, r)
r = step("a", ("Tap “Done”.", "Done"), PICK + ["11 [text]", "Preview [tap]", "Done [tap]"], told); assert r["label"] == "Done", r
for labels, label, say in [(GAL2, "0:15", "Tap your video."), (EDIT0, None, "One moment. Your video is still loading."), (EDIT1, "Next", "Tap “Next” to go on with your video."),
                           (DETAILS, "Upload Short", "Tap “Upload Short” to put your video on YouTube.")]:
    r = step("a", WRONG, labels, told, note="They waited. Look at the screen again." if labels is EDIT1 else "")
    assert (r["label"], r["say"], r["asked"], r["done"]) == (label, say, 0, False), (say, r)
r = step("a", WRONG, CHANNEL, told, tapped=True)
assert r["done"] and r["say"] == main._UPLOADING_NOW, r
assert problems("a") == [], problems("a")

# 2. Not a page of the road, or not going anywhere: the AI looks
AI = ("Tap “More” for that.", "More")
assert step("b", AI, EDIT1, ["Tap “Next” to go on with your video."] * 2)["asked"] >= 1          # said twice, still here
assert step("b2", AI, EDIT0, [main._EDITOR_WAIT] * 3)["asked"] >= 1                               # it never came
assert step("b3", AI, EDIT1, ["x"], stuck=True, note="I want to add music first")["asked"] >= 1   # Help
assert step("b4", AI, EDIT1, ["x"], note="They tapped Skip on “Next”")["asked"] >= 1
assert step("b5", AI, HOME, ["Tap “Create” to start your upload."])["asked"] >= 1                 # Create did not open
assert step("b6", AI, DETAILS + ["Upload failed [text]", "Retry [tap]"], ["x"])["asked"] >= 1
for g in ("Add captions to my YouTube video", "Post a comment on YouTube", "Upload a photo to Facebook", "Watch YouTube offline"):
    assert step("b7" + g[:5], AI, HOME, ["Tap “YouTube”."], goal=g)["asked"] >= 1, g
# a video is chosen on the gallery: Next shows, and it is the step
r = step("b8", AI, GAL2 + ["Next [tap]"], ["Tap your video."]); assert r["label"] == "Next" and r["asked"] == 0, r
# YouTube's older menu after Create
r = step("b9", AI, ["Create [text]", "Create a Short [tap]", "Upload a video [tap]", "Go live [tap]", "Close [tap]"], ["Tap “Create” to start your upload."])
assert r["label"] == "Upload a video" and r["asked"] == 0, r

# 3. In any app, on any task that makes something: never "Exit editor", and never the button that throws the work away
APP = ["Exit editor [tap]", "Crop [tap]", "Draw [tap]", "Sticker [tap]", "Music [tap]", "Caption [tap]", "Speed [tap]", "Volume [tap]", "Add clip [tap]"]
r = step("c", ("Tap “Exit editor” to go back.", "Exit editor"), APP, ["Tap your video."], goal="Post a video on TikTok")
assert r["label"] is None and r["say"] == "One moment. This page is still loading." and problems("c") == [], (r, problems("c"))
r = step("c2", ("Tap “Exit editor” to go back.", "Exit editor"), APP, ["One moment. This page is still loading."] * 3, goal="Post a video on TikTok")
assert r["label"] is None and r["say"] == "Look for “Next”, “Done” or “Post” on this screen, and tap it.", r
assert step("c3", ("Tap “Exit editor”.", "Exit editor"), APP, ["x"], stuck=True, note="I picked the wrong video", goal="Post a video on TikTok")["label"] == "Exit editor"
r = step("c4", ("Tap “Continue” to leave the editor and delete your edits.", "Continue"), ASK, ["Tap your video."])
assert r["label"] == "Cancel" and r["say"] == "Tap “Cancel” to keep your work.", r
r = step("c5", ("Tap “Discard”.", "Discard"), ["Discard post? [text]", "You'll lose this post. [text]", "Keep editing [tap]", "Discard [tap]"], ["x"], goal="Post a photo on Facebook")
assert r["label"] == "Keep editing", r
# ...but when that is what they asked for, or nothing is being thrown away, the step stands
assert step("c6", ("Tap “Delete”.", "Delete"), ["Delete video? [text]", "Cancel [tap]", "Delete [tap]"], ["x"], goal="Delete a video I uploaded")["label"] == "Delete"
assert step("c7", ("Tap “Continue”.", "Continue"), ["Share to Facebook [text]", "Cancel [tap]", "Continue [tap]"], ["x"], goal="Share a post on Facebook")["label"] == "Continue"

# 4. A second ask only while there is time, and never for long
main.AGAIN_UNTIL, main.AGAIN_SECONDS = 0.3, 3.2
S = ["Search [tap]", "Library [tap]", "Files [tap]", "Help [tap]"]
MISSING = ("Tap “Save as” to keep it.", "Save as")
r = step("d", [MISSING, ("Tap “Files”.", "Files")], S, ["x"], goal="Find a file", slow=[0, 0]); assert r["asked"] == 2 and r["label"] == "Files", r
r = step("d2", [MISSING, ("Tap “Files”.", "Files")], S, ["x"], goal="Find a file", slow=[0.5, 0]); assert r["asked"] == 1, r
t = time.time(); r = step("d3", [MISSING, ("Tap “Files”.", "Files")], S, ["x"], goal="Find a file", slow=[0, 4, 4]); assert time.time() - t < 4, (time.time() - t, r)

# 5. The day's fixes are used up: the reports still arrive, without starting the paid fixer
made = []
today = time.strftime("%Y-%m-%dT00:31:00Z", time.gmtime())
old = [{"number": n, "state": "closed", "created_at": today, "body": "<!-- watch-id: old%d -->" % n} for n in (147, 148, 149)]
async def gh(method, path, body):
    if method == "GET": return [i for i in old + made if ("labels=ai-fix" in path) == (i.get("label", "ai-fix") == "ai-fix")]
    if path.endswith("/labels"): made[-1]["label"] = body["labels"][0]; return {}
    made.append({"number": 200 + len(made), "state": "open", "created_at": today, **body}); return made[-1]
main._github = gh
H = dict(x_app_token="tok", x_install_id="w", x_tester="1")
run(main.event(main.Event(event="start", guide="ai"), **H))
for k in range(3): step("w", ("Tap “More”.", "More"), ["More [tap]", "Help [tap]", "About [tap]"], ["Tap “More”."], goal="Change my name", tapped=True)
main._claude_client = Client([json.dumps({"problems": []})])
rv = run(main.watch_review(**H)); assert rv["problems"] and rv["limits"]["problems"] == 20, rv
out = run(main.watch_send(main.WatchSend(ids=[p["id"] for p in rv["problems"]], report=True), **H))
assert out["sent"] >= 1 and not out["wait"], out
assert {i["label"] for i in made} == {"watch-report"}, made      # 3 fixes today already: no "ai-fix"
n = len(made); main._sessions["w"]["review"][0].pop("sent", None)
assert run(main.watch_send(main.WatchSend(ids=[rv["problems"][0]["id"]], report=True), **H))["sent"] == 0 and len(made) == n   # never twice
old.clear(); made.clear(); [c.pop("sent", None) for c in main._sessions["w"]["review"]]
run(main.watch_send(main.WatchSend(ids=[p["id"] for p in rv["problems"]], report=True), **H))
assert made[0]["label"] == "ai-fix", made      # a new day: the first ones go to the fixer, as before

# 6. Staged
for v in set(main.STAGED.values()): main._launch["live"][v] = time.time() - 25 * 3600
main._launch["live"]["1.25"] = time.time()
assert step("e", ("Tap “Next”.", "Next"), EDIT1, ["Tap your video."], "")["asked"] >= 1
main._launch["live"]["1.25"] = time.time() - 25 * 3600
assert step("e2", WRONG, EDIT1, ["Tap your video."], "")["asked"] == 0
assert main.SERVER_VERSION >= "1.25"
print("an upload on YouTube: every page at once and right; work is never thrown away; reports always arrive")
