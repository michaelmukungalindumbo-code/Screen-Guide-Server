import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
run = asyncio.run

# The owner's phone, 23 Dec (v0.153, server 1.20), "How do I cancel a payment subscription for an app". The Play Store's
# page of that subscription said "Canceled" and when it ends. The guide said "Tap the arrow to return to your subscriptions
# list.", took him back in, and then "The ... subscription is already canceled, so tap the arrow to go": round and round.


class Msgs:
    def __init__(self, out): self.out = list(out)
    async def create(self, **kw):
        class U: input_tokens = 900; output_tokens = 40
        class B: type = "text"; text = self.out.pop(0)
        class M: content = [B()]; usage = U(); stop_reason = "end_turn"
        return M()
class Client:
    def __init__(self, out): self.messages = Msgs(out)


def ans(say, label=None, done=False): return json.dumps({"label": label, "say": say, "done": done, "x": None, "y": None, "look_for": None})


GOAL = "How do I cancel a payment subscription for an app"
PAGE = ["Navigate up [tap]", "Manage subscription [text]", "\u2026 [text]", "Alerts [text]", "Canceled [text]", "Your subscription will end on Jan 8, 2027 [text]",
        "Resubscribe [tap]", "Primary payment method [text]", "Update [tap]", "Backup payment method [text]", "Set up [tap]", "Your plan includes [text]"]
LIST = ["Navigate up [tap]", "Subscriptions [text]", "Active [text]", "\u2026 [tap]", "Canceled [text]", "Your subscription will end on Jan 8, 2027 [text]"]
BACK = ("Tap the arrow to return to your subscriptions list.", "Navigate up")
SAID = ("The app\u2019s subscription is already canceled, so tap the arrow to go back.", "Navigate up")


def step(i, out, labels, goal=GOAL, tester="1", told=("Tap \u201cSubscriptions\u201d.",)):
    main._claude_client = Client([ans(*out)] * 3)
    return run(main.next_step(main.Next(goal=goal, labels=list(labels), history=list(told)), x_app_token="tok", x_install_id=i, x_tester=tester))


# 1. The replay: both sentences he got on that page
for n, out in enumerate((BACK, SAID)):
    r = step("a%d" % n, out, PAGE)
    assert r["done"] and r["label"] is None, r
    assert r["say"] == "This subscription is cancelled. You can use it until Jan 8, 2027. There is nothing more to do.", r
# 2. The list can hold others that are active: the helper goes on there
r = step("b", ("Tap the subscription you want to cancel.",), LIST)
assert not r["done"], r
# 3. Not cancelled yet
ACTIVE = [l for l in PAGE if not l.startswith(("Canceled", "Your subscription", "Resubscribe"))] + ["Cancel subscription [tap]"]
r = step("c", ("Tap \u201cCancel subscription\u201d.", "Cancel subscription"), ACTIVE)
assert not r["done"], r
# 4. Another goal on that page
r = step("d", BACK, PAGE, goal="Change my payment method for a subscription")
assert not r["done"], r

# 5. In the helper's own words, in any app, only when it is what they asked for and the step only leaves
so = main._already_so
assert so(GOAL, *SAID) == "The app\u2019s subscription is already canceled. There is nothing more to do."
assert so("Install WhatsApp", "WhatsApp is already installed, so tap the back arrow to go back.", "Navigate up") == "WhatsApp is already installed. There is nothing more to do."
assert so("Turn on Bluetooth", "Bluetooth is already on. Tap the back arrow.", "Navigate up") == "Bluetooth is already on. There is nothing more to do."
assert not so("Send a photo on WhatsApp", "WhatsApp is already installed, so tap the back arrow to go back.", "Navigate up")
assert not so("Connect my speaker with Bluetooth", "Bluetooth is already on, so tap the back arrow.", "Navigate up")
assert not so("Install WhatsApp", "WhatsApp is already installed, so tap Open.", "Open")
assert not so("Turn off Bluetooth", "Bluetooth is already on, so tap the back arrow.", "Navigate up")

# 6. Staged
for v in set(main.STAGED.values()):
    main._launch["live"][v] = time.time() - 25 * 3600
main._launch["live"][main.STAGED["already_so"]] = time.time()
assert not step("e", BACK, PAGE, tester="")["done"]
main._launch["live"][main.STAGED["already_so"]] = time.time() - 25 * 3600
assert step("f", BACK, PAGE, tester="")["done"]
assert main.SERVER_VERSION >= "1.21"
print("what they asked for is so already: the guide ends and says so")
