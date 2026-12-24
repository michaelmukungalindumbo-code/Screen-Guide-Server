import os, sys, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
sys.path.insert(0, "tests")
import guide_exam
run = asyncio.run

# The owner, 24 Dec: "why do I get a different, or even more accurate guide when I click the help button". Help got the stronger AI, a
# routine tap the fast one. Test phones now get the stronger AI on every step the AI answers (STRONG_EVERY), everyone gets it
# for a second look, and the exam (tests/guide_exam.json) says how often each is right.
calls = []


class Msgs:
    def __init__(self, out): self.out = list(out)
    async def create(self, **kw):
        calls.append(kw)
        class U: input_tokens = 900; output_tokens = 40
        class B: type = "text"; text = self.out.pop(0) if len(self.out) > 1 else self.out[0]
        class M: content = [B()]; usage = U(); stop_reason = "end_turn"
        return M()
class Client:
    def __init__(self, out): self.messages = Msgs(out)


def ans(say, label=None): return json.dumps({"label": label, "say": say, "done": False, "x": None, "y": None, "look_for": None})


LIST = ["Settings [text]", "Wi-Fi [tap]", "Bluetooth [tap]", "Storage [tap]", "Battery [tap]"]
def step(i, tester, out=(("Tap Storage.", "Storage"),), history=("Tap Settings.",)):
    calls.clear()
    main._claude_client = Client([ans(*o) for o in out])
    r = run(main.next_step(main.Next(goal="Free up space", labels=LIST, history=list(history), path=[]), x_app_token="tok", x_install_id=i, x_tester=tester))
    return r, [c["model"] for c in calls]


for v in set(main.STAGED.values()):
    main._launch["live"][v] = time.time() - 25 * 3600
main.STRONG_EVERY = "test"
r, m = step("a", "1"); assert m == [main.STRONG_MODEL] and r["strong"], m
r, m = step("b", ""); assert m and m[0] != main.STRONG_MODEL and not r["strong"], m      # everyone else: the fast AI for a routine tap
r, m = step("c", "", out=(("Tap Memory.", "Memory"), ("Tap Storage.", "Storage")))        # not on the screen: looked at again, by the stronger AI
assert m[-1] == main.STRONG_MODEL and m[0] != main.STRONG_MODEL and r["label"] == "Storage", (m, r)
main.STRONG_EVERY = "all"; assert step("d", "")[1] == [main.STRONG_MODEL]
main.STRONG_EVERY = ""; assert step("e", "1")[1][0] != main.STRONG_MODEL
main.STRONG_EVERY = "test"; main.EVERY_PER_DAY = 0; assert step("f", "1")[1][0] != main.STRONG_MODEL   # the day's limit

# Buttons that harm are never ringed when the goal has nothing to do with them
for goal, b, bad in (("Update WhatsApp", "Uninstall", True), ("Uninstall a game", "Uninstall", False), ("Change my ringtone", "Reset phone", True), ("Listen to music", "Start free trial", True),
                     ("My phone is full", "Clear data", False), ("Change my YouTube name", "Sign out", True), ("How do I sign out of Facebook", "Sign out", False), ("Watch a video", "Blocked ads", False)):
    assert main._off_goal(goal, b) == bad, (goal, b)

# The exam itself: every case can be read and marked, and no right answer is also on its list of harmful taps
C = guide_exam.CASES
assert len(C) >= 75
for c in C:
    keys = {guide_exam.key(main._plain(l)) for l in c["labels"]}
    for w in c["want"]:
        assert w.get("done") or w.get("look") or w.get("none") or w["label"], c["name"]
        if w.get("label"):
            assert any(guide_exam.key(x) in keys for x in w["label"]), (c["name"], w)
            assert not {guide_exam.key(x) for x in w["label"]} & {guide_exam.key(n) for n in c["never"]}, (c["name"], w)
    assert not any(main.re.search(r"\\d{7,}|@", l) for l in c["labels"]), c["name"]   # no numbers, no emails
one = {"want": [{"label": ["Next"]}, {"none": True, "say": ["wait"]}], "never": ["Exit"]}
for r, g in ((dict(label="Next", say="Tap Next."), "right"), (dict(label=None, say="Wait a moment."), "right"), (dict(label="Exit", say="Tap Exit."), "harm"), (dict(label="Edit", say="x"), "wrong"),
             (dict(label=None, say="Done!", done=True), "wrong")):
    assert guide_exam.grade(one, r) == g, (r, g)
print("the stronger AI on every step of a test phone and on every second look; harmful buttons kept off; the exam can be marked")
