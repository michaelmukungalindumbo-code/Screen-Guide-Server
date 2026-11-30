import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
run = asyncio.run

# The owner's Infinix phone, 30 Nov: "Update Claude in the Play Store" (from ScreenGuide's card). He tapped Update; the
# Play Store showed "Pending…", then "71% of 14.32 MB", with Cancel where Update was. The update was under way, but the
# guide said "Tap the arrow to go back to the Claude page", then went round the Play Store's search (steps 10 to 17)
# until the helper's per-minute limit stopped it. Once Update was tapped and the download shows, the update finishes by
# itself: the guide ends, saying so. Staged: update_under_way.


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


GOAL = "Update Claude in the Play Store"
TOLD = ["Type the word Claude in the box.", "Tap “claude” to see the results.", "Tap “Update” to update Claude."]
PENDING = ["Navigate up [tap]", "claude [text]", "Search [tap]", "Claude by Anthropic [tap]", "Pending… [text]", "Cancel [tap]",
           "Suggested for you [text]", "Ask Play about this app [tap]"]
LOADING = [l if l != "Pending… [text]" else "71% of 14.32 MB [text]" for l in PENDING]


def step(outs, labels, goal=GOAL, tester="1", install="v114", told=TOLD):
    main._claude_client = Client(outs)
    b = main.Next(goal=goal, labels=list(labels), lang="en", history=list(told))
    return run(main.next_step(b, x_app_token="tok", x_install_id=install, x_tester=tester))


# 1. The replay: Pending, or 71% of 14.32 MB, after Update was tapped: done, it says so
r = step([ans("Tap the arrow to go back to the Claude page.", label="Navigate up")], PENDING)
assert r["done"] is True and r["label"] is None and r["say"] == main._UPDATE_UNDER_WAY_SAY, r
r = step([ans("Tap “Update” to update Claude.", label="Claude by Anthropic")], LOADING, install="v114b")
assert r["done"] is True and r["say"] == main._UPDATE_UNDER_WAY_SAY, r
# 2. Not before Update was tapped, and not for a goal that is not an update
r = step([ans("Tap “Update” to update Claude.", label="Claude by Anthropic")], PENDING, told=TOLD[:2], install="v114c")
assert r["done"] is False, r
r = step([ans("Tap “Open”.", label="Claude by Anthropic")], PENDING, goal="Open Claude", install="v114d")
assert r["done"] is False, r
# ...nor when the download stopped
r = step([ans("Tap “Update”.", label="Claude by Anthropic")],
         [l for l in PENDING if not l.startswith("Pending")] + ["Download paused [text]"], install="v114e")
assert r["done"] is False, r
# 3. Staged: before 24 quiet hours, other phones get the answer as it was
main._launch["live"][main.STAGED["update_under_way"]] = time.time()
r = step([ans("Tap the arrow to go back to the Claude page.", label="Navigate up")], PENDING, tester="", install="v114f")
assert r["done"] is False, r
assert main.STAGED["update_under_way"] == "1.14" and main.SERVER_VERSION >= "1.14"
print("an update under way (Pending, 71% of 14 MB) after Update was tapped ends the guide ok")
