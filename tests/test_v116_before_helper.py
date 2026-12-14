import os, asyncio, json
os.environ.update(ADMIN_KEY="k")
import main
run = asyncio.run

# The owner's phone, 14 Dec, "Which app is using up my data?" on mobile data (through the relay). ScreenGuide's own guide
# took him through "Tap “Settings”.", "Tap “SIM & Network Settings”." and "Tap “Data Usage” …"; the helper went on from
# the data screen and finished well ("YouTube used 120 MB … You are done."). The watcher's review saw only the helper's
# steps and reported: "Step 1 says … … …, not Settings … Start the guide from the Settings app". The review is now told
# the steps he had already followed, and that the guide did not start at step 1.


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


def H(i): return dict(x_app_token="tok", x_install_id=i, x_tester="1")
def J(label, say, done=False): return json.dumps({"label": label, "say": say, "done": done, "x": None, "y": None, "look_for": None})


GOAL = "Check which apps use the most data"
BEFORE = ["Tap “Settings”.", "Tap “SIM & Network Settings”.", "Tap “Data Usage” to see which apps use the most data."]
NETWORK = ["Network Assistant [text]", "SIM-1 [text]", "Package Setup [tap]", "Data Consumption Trend [text]",
           "Data Usage Ranking [tap]", "Navigate up [tap]"]


def text_of(call):
    return " ".join(c.get("text", "") if isinstance(c, dict) else str(c)
                    for m in call["messages"] for c in (m["content"] if isinstance(m["content"], list) else [m["content"]]))


run(main.event(main.Event(event="start", guide="ai"), **H("b1")))
main._claude_client = Client([J("Data Usage Ranking", "Tap “Data Usage Ranking” to see which apps use the most data.")] * 2)
run(main.next_step(main.Next(goal=GOAL, labels=NETWORK, history=list(BEFORE)), **H("b1")))
s = main._sessions["b1"]
assert s["before"][:2] == BEFORE[:2] and len(s["before"]) == 3, s["before"]   # words it does not know are hidden, as everywhere

main._claude_client = c = Client([json.dumps({"problems": []})])
run(main._watch_review_cards(s))
u = text_of(c.messages.calls[-1])
assert "<before_helper>" in u and "Tap “SIM & Network Settings”." in u and "did not start at step 1" in u, u[:600]

# A guide the helper started itself: nothing before it, nothing said
run(main.event(main.Event(event="start", guide="ai"), **H("b2")))
main._claude_client = Client([J("Settings", "Tap “Settings”.")] * 2)
run(main.next_step(main.Next(goal=GOAL, labels=["Settings [tap]", "Phone [tap]"], history=[]), **H("b2")))
main._claude_client = c = Client([json.dumps({"problems": []})])
run(main._watch_review_cards(main._sessions["b2"]))
assert "<before_helper>" not in text_of(c.messages.calls[-1])

# What the person typed in the Help chat is never kept as a step
run(main.event(main.Event(event="start", guide="ai"), **H("b3")))
main._claude_client = Client([J("Data Usage Ranking", "Tap “Data Usage Ranking”.")] * 2)
run(main.next_step(main.Next(goal=GOAL, labels=NETWORK, history=["User said: where is it", "Told: Tap “Settings”."]), **H("b3")))
assert main._sessions["b3"]["before"] == ["Tap “Settings”."], main._sessions["b3"]["before"]

assert main.SERVER_VERSION >= "1.16"
print("the review knows the steps before the helper's first")
