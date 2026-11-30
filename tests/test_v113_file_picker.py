import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
run = asyncio.run

# #121, #122 (the owner's Infinix phone, 30 Nov, "Send a … as an attachment in the Gmail app"). Android's file picker
# opened on "Recent", its own title (plain words, not a button). The guide said "Tap “Recent” to see your newest files
# first" twice, with the ring on the title: nothing happened, and Help was needed. On a file picker, a section name that is
# only the page's title is not a step: they pick their file here, or search for it. Staged: picker_title.
# On the search results the guide said "Tap the file you want to upload." with no ring, on purpose (the person chooses
# their own file); the watcher reported it as "Could not point". It no longer does.


class Msgs:
    def __init__(self, out): self.out = list(out); self.calls = []
    async def create(self, **kw):
        self.calls.append(kw)
        class U: input_tokens = 900; output_tokens = 40
        class B: type = "text"; text = self.out.pop(0)
        class M: content = [B()]; usage = U(); stop_reason = "end_turn"
        return M()
class Client:
    def __init__(self, out): self.messages = Msgs(out)


def ans(say, label=None, done=False):
    return json.dumps({"label": label, "say": say, "done": done, "x": None, "y": None, "look_for": None})


GOAL = "Send a … as an attachment in the Gmail app"
# The report's step 8 screen (Android's file picker on "Recent")
RECENT = ["Show roots [switch off]", "Recent [text]", "Search [tap]", "More options [tap]", "… [switch off]", "… [text]", "… [tap]",
          "Images [switch off]", "Audio [switch off]", "Videos [switch off]", "… [tap]", "… [tap]", "… [tap]", "Drive [tap]",
          "Photos [tap]"] + ["… [text]"] * 10
# The report's step 12 screen (search results)
RESULTS = ["Back [switch off]", "… [switch off]", "Files [text]", "… [tap]", "Images [switch off]", "Audio [switch off]",
           "Videos [switch off]", "… [typing]", "… [tap]", "… [tap]", "… [tap]", "… [tap]", "… [tap]", "Drive [tap]", "Photos [tap]",
           "… [text]", "… [text]", "… [text]", "… [text]", "… [text]"]
# The picker's side list ("Show roots"), where Recent is a real row
ROOTS = ["Navigate up [tap]", "Recent [tap]", "Images [tap]", "Videos [tap]", "Audio [tap]", "Documents [tap]", "Downloads [tap]",
         "Drive [tap]", "Photos [tap]"]
TOLD = ["Tap “Files” to find your … on your phone."]


def step(outs, labels, goal=GOAL, tester="1", install="v113", told=TOLD):
    main._claude_client = Client(outs)
    b = main.Next(goal=goal, labels=list(labels), lang="en", history=list(told))
    return run(main.next_step(b, x_app_token="tok", x_install_id=install, x_tester=tester))


# 1. The replay: never the ring on the page's own title; pick your file here, or search
r = step([ans("Tap “Recent” to see your newest files first. You are doing well.", label="Recent")], RECENT)
assert r["label"] is None and r["say"] == main._PICKER_TITLE_SAY, r
assert "Search" in r["say"]
# 2. In the side list, Recent is a real row: as before
r = step([ans("Tap “Recent” to see your newest files.", label="Recent")], ROOTS, install="v113b")
assert r["label"] == "Recent", r
# ...and another goal on the same screen: as before
r = step([ans("Tap “Recent”.", label="Recent")], RECENT, goal="Look at my files", install="v113c")
assert r["label"] == "Recent", r

# 3. The watcher: "Tap the file you want to upload." on the search results is choosing, not "could not point"
r = step([ans("Tap the file you want to upload.")], RESULTS, install="v113w")
assert r["label"] is None and r["say"] == "Tap the file you want to upload.", r
assert not any(p["kind"] == "no_point" for p in main._sessions["v113w"]["problems"]), main._sessions["v113w"]["problems"]
# ...but an instruction with nothing pointed at, off a picker, still is
r = step([ans("Tap the blue button.")], ["Home [tap]", "Settings [tap]", "Help [tap]"], goal="Change my ringtone", install="v113x",
         told=["Tap “Settings”."])
assert any(p["kind"] == "no_point" for p in main._sessions["v113x"]["problems"]), (r, main._sessions["v113x"]["problems"])

# 4. Staged: before 24 quiet hours, other phones get the answer as it was
main._launch["live"][main.STAGED["picker_title"]] = time.time()
r = step([ans("Tap “Recent” to see your newest files first.", label="Recent")], RECENT, tester="", install="v113d")
assert r["label"] == "Recent", r
assert main.STAGED["picker_title"] == "1.13" and main.SERVER_VERSION >= "1.13"
print("file picker: never its own title; choosing a file is not \"could not point\" ok")
