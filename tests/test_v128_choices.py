import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
run = asyncio.run
Q = lambda w: "\u201c%s\u201d" % w

# The owner's phone, 23 Dec, app 0.163, looking for a job in Chrome. On Google's list of jobs: "Look at the results below and tap the
# company's official website that you want." with the ring on the search box, and no company website in that list. Each
# scroll brought other words for the same step (4 of 5, 5 of 5, "Almost there"), and the watcher flashed red each time.
# Before that, "Tap New tab" while the page was still loading.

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


def ans(say, label=None, look=None): return json.dumps({"label": label, "say": say, "done": False, "x": None, "y": None, "look_for": look})


GOAL = "Apply for a job on a company's own website using Chrome"
BAR = ["Open the home page [tap]", "Connection is secure [tap]", "google.com/search [tap]", "New tab [tap]", "11 open tabs, tap to switch tabs [tap]",
       "Customize and control Google Chrome [tap]"]
TABS = ["job search zambia [tap]", "Clear [tap]", "AI Mode [tap]", "All [tap]", "Jobs [selected]", "News [tap]", "Images [tap]", "Date posted [tap]", "Job type [tap]", "Choose area [tap]"]
ROWS = ["Job one [tap]", "A clinic [text]", "A town [text]", "via Job Site One [text]", "27 days ago [text]", "Full-time [text]",
        "Job two [tap]", "A company [text]", "via Job Site Two [text]", "Job three [tap]", "via Job Site Three [text]"]
LIST = BAR + TABS + ["Jobs [text]", "Job postings [tap]", "Saved jobs [tap]", "Following [tap]"] + ROWS
HIS = "Look at the results below and tap the company's official website that you want."
n = [0]


def step(say, label=None, labels=LIST, tester="1", goal=GOAL, history=("Tap %s." % Q("Chrome"), "Tap %s to see job results from your search." % Q("Jobs")), look=None, note="", stuck=False, i=None):
    n[0] += 1
    calls.clear()
    main._claude_client = Client([ans(say, label, look)] * 4)
    return run(main.next_step(main.Next(goal=goal, labels=list(labels), history=list(history), path=["Home screen", "Chrome"], note=note, stuck=stuck),
                              x_app_token="tok", x_install_id=i or "i%d" % n[0], x_tester=tester))


# 1. His screen: the step is ready (no AI), about jobs and not websites, nothing ringed, and the watcher does not call it a problem
r = step(HIS, "job search zambia")
assert r["label"] is None and r["say"] == main._JOB_SAY and not calls and r["watch"] == 0 and r["look_for"] is None, r
# ... and after each scroll it is the same step in the same words (the phone then keeps it and its number)
for _ in range(3):
    r = step("Keep scrolling to see more results.", labels=BAR[3:] + ROWS, history=(main._JOB_SAY,), note="They scrolled the list.", i="same")
    assert r["say"] == main._JOB_SAY and not calls and r["watch"] == 0, r
# Said already and they did something else, one job is open, they press Help, or it is not about work: the AI looks
for kw in (dict(history=(main._JOB_SAY,)), dict(labels=LIST + ["Apply on Job Site One [tap]"]), dict(stuck=True), dict(goal="Turn on dark mode in Chrome"),
           dict(labels=["job sear [typing]"] + LIST), dict(note="They typed in a box.")):
    r = step("Tap %s." % Q("Date posted"), "Date posted", **kw)
    assert calls and r["say"] != main._JOB_SAY, (kw, r)
r = step("Tap %s." % Q("Apply on Job Site One"), None, labels=LIST + ["Apply on Job Site One [tap]"])
assert r["label"] == "Apply on Job Site One", r

# 2. The same words on any other page: they choose, so the ring is never on something else (staged: choice_no_ring)
SITES = BAR + ["zambian mining jobs [tap]", "All [selected]", "Images [tap]", "News [tap]", "Company one [tap]", "Careers - Company two [tap]"]
for say in (HIS, "Scroll down the results and tap the company's official website you want.", "Choose the job you want, then tap it. If you do not see it, keep scrolling.",
            "Tap the website you want.", "Keep scrolling to see more results. Choose the company's own website if you see it."):
    r = step(say, "zambian mining jobs", labels=SITES)
    assert r["label"] is None and r["say"].rstrip(".") in say and r["watch"] == 0, (say, r)
# The words name the button, or first something else is tapped: its ring stays
for say, label in (("Tap %s to choose the file you want." % Q("Images"), "Images"), ("Tap the search box, then type the job you want.", "zambian mining jobs"),
                   ("Tap the %s tab you want." % Q("News"), "News"), ("Type the name of the company you want.", "zambian mining jobs"),
                   ("Tap the pictures button to pick the photo you want.", "Images"), ("Tap %s." % Q("Careers - Company two"), "Careers - Company two")):
    r = step(say, label, labels=SITES)
    assert r["label"] == label, (say, r)
# Nothing pointed at, and not a choice of theirs: still a problem for the watcher
assert step("Tap the blue button.", None, labels=SITES)["watch"] == 1

# 3. Only the browser's own buttons were read: the page is still loading. Never "Tap New tab".
r = step("Tap %s to open a new page for your search." % Q("New tab"), "New tab", labels=BAR, history=("Tap %s." % Q("Chrome"),))
assert r["label"] is None and r["say"] == main._PAGE_WAIT_SAY and not calls, r
for w in ("Site information [tap]", "View site information [tap]", "Your connection to this site is not private [tap]", "Connection is not secure. Site information [tap]"):
    assert main._page_unread([BAR[0], w] + BAR[2:]), w
assert not main._page_unread(SITES) and not main._page_unread(LIST)

# 4. Everyone else gets the two new rules after a quiet day
for v in set(main.STAGED.values()):
    main._launch["live"][v] = time.time() - 25 * 3600
main._launch["live"]["1.28"] = time.time()
assert step(HIS, "job search zambia", tester="")["label"] == "job search zambia"
main._launch["live"]["1.28"] = time.time() - 25 * 3600
assert step(HIS, "job search zambia", tester="")["say"] == main._JOB_SAY
assert step(HIS, "zambian mining jobs", labels=SITES, tester="")["label"] is None
assert main.SERVER_VERSION >= "1.28"
print("they choose: no ring on something else; the list of jobs has its step ready; a page still loading is waited for")
