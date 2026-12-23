import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
run = asyncio.run

# #108 (Photos) and the owner's phone, 23 Dec (Play Store): "Tap your profile picture. It is a round picture or letter."
# with no ring: the button's name holds an email, so the phone left it out. App 0.155 sends it as "Account and settings".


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


PLAY = ["Account and settings [tap]", "Notifications [tap]", "Top charts [tap]", "Kids [tap]", "Games [tap]", "Apps [selected]", "Search [tap]", "You [tap]"]
SAID = "You are in the Play Store. Tap your profile picture. It is a round picture or letter."


def step(i, out, labels=PLAY, tester="1"):
    main._claude_client = Client([ans(*out)] * 3)
    return run(main.next_step(main.Next(goal="How do I cancel a payment subscription for an app", labels=list(labels), history=["Tap \u201cPlay Store\u201d."]),
                              x_app_token="tok", x_install_id=i, x_tester=tester))


# 1. The replay: his sentence, with no button named
r = step("a", (SAID,))
assert r["label"] == "Account and settings" and "profile picture" in r["say"], r
# 2. The helper names the button: the person sees a round picture, not those words
r = step("b", ("Tap \u201cAccount and settings\u201d.", "Account and settings"))
assert r["label"] == "Account and settings" and "profile picture" in r["say"] and "Account and settings" not in r["say"], r
# 3. Older apps do not send it: as before
r = step("c", (SAID,), PLAY[1:])
assert r["label"] is None and "profile picture" in r["say"], r
# 4. Another button, or plain words on a page, are left alone
assert main._profile_ring("Search", "Tap \u201cSearch\u201d.", PLAY) == ("Search", "Tap \u201cSearch\u201d.")
assert main._profile_ring(None, SAID, ["Account and settings [text]"]) == (None, SAID)
# 5. Staged
for v in set(main.STAGED.values()):
    main._launch["live"][v] = time.time() - 25 * 3600
main._launch["live"][main.STAGED["profile_ring"]] = time.time()
assert step("d", (SAID,), tester="")["label"] is None
main._launch["live"][main.STAGED["profile_ring"]] = time.time() - 25 * 3600
assert step("e", (SAID,), tester="")["label"] == "Account and settings"
assert main.SERVER_VERSION >= "1.22"
print("the profile picture gets its ring, without the email")
