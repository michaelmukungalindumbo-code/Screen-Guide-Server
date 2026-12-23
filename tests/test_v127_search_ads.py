import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
run = asyncio.run
Q = lambda w: "\u201c%s\u201d" % w

# The owner's phone, 23 Dec, app 0.162, looking for jobs in Chrome: on Google's results the guide said "This is an ad. Wait a few
# seconds for Skip ad" again and again. Each sponsored result has a small button named "Why this ad?"; that is not an ad that
# covers the screen. And "Tap "Job Search Zambia: Jobs in Zambia"" stood there with that result further down the page.


class Msgs:
    def __init__(self, out): self.out = list(out)
    async def create(self, **kw):
        class U: input_tokens = 900; output_tokens = 40
        class B: type = "text"; text = self.out.pop(0) if len(self.out) > 1 else self.out[0]
        class M: content = [B()]; usage = U(); stop_reason = "end_turn"
        return M()
class Client:
    def __init__(self, out): self.messages = Msgs(out)


def ans(say, label=None, look=None): return json.dumps({"label": label, "say": say, "done": False, "x": None, "y": None, "look_for": look})


BAR = ["job search zambia [tap]", "Clear [tap]", "AI Mode [tap]", "All [selected]", "Jobs [tap]", "News [tap]", "Images [tap]", "Choose area [tap]"]
ADS = ["Sponsored Results [text]", "FlexJobs [tap]", "260 Remote Jobs in Zambia: Work from\u2026 [tap]", "Why this ad? [tap]", "Make $2k A Week Remotely [tap]", "Stay At Home Mom Jobs [tap]"]
REAL = ["Hide sponsored results [tap]", "Job Search Zambia: Jobs in Zambia [tap]", "About this result [tap]", "Go Zambia Jobs [tap]"]
GOAL = "Apply for a job online in Chrome"
SITE = "Job Search Zambia: Jobs in Zambia"


def step(i, say, label=None, labels=BAR + ADS, tester="1", goal=GOAL, path=("Home screen", "Chrome"), history=("Tap the search bar.",), look=None):
    main._claude_client = Client([ans(say, label, look)] * 4)
    return run(main.next_step(main.Next(goal=goal, labels=list(labels), history=list(history), path=list(path)), x_app_token="tok", x_install_id=i, x_tester=tester))


# 1. The replay: the helper's own words stay
r = step("a", "These are ads. Scroll down to find real search results, not the ads.")
assert "Skip ad" not in r["say"] and "Scroll down" in r["say"], r
r = step("b", "Tap %s to open a real job site." % Q(SITE), SITE, BAR + ADS + REAL)
assert r["label"] == SITE and "Skip ad" not in r["say"], r
# 2. The same small names on a page of a website or a news app, in whatever form
for w in ("Why this ad?", "AdChoices", "Advertisement", "Ad choices"):
    assert not main._ad_covers([w + " [tap]"] + BAR), w
    assert main._ad_covers([w + " [text]", "Install [tap]", "Close [tap]"]), w     # few words: the ad is the screen
# 3. An ad that really covers the screen, however many words are under it (YouTube)
for w in ("Skip ad", "Skip in 5", "Close ad", "Visit advertiser", "Ad 1 of 2 \u00b7 0:05", "Ad \u00b7 0:15", "Your video will play after ads"):
    assert main._ad_covers([w + " [tap]"] + BAR + REAL), w
r = step("c", "Tap %s." % Q("Install"), "Install", ["Visit advertiser [tap]", "Install [tap]", "Skip ad [tap]"] + BAR, goal="Watch a video on YouTube")
assert r["label"] == "Skip ad", r

# 4. The result is further down: scroll to it, and the phone rings it when it shows (staged: scroll_to_result)
for say, label in (("Tap \"%s\" to open a real job site." % SITE, None), ("Tap %s to open a real job site." % Q(SITE), SITE)):
    r = step("d" + str(bool(label)), say, label)
    assert r["label"] is None and r["look_for"] == SITE and r["say"].startswith("Scroll down to find %s" % Q(SITE)), r
# Their own search words in the box are not the result (it was rung), nor with the box still open
r = step("d3", "Tap %s." % Q(SITE), SITE, ["job search zambia [typing]"] + BAR[1:] + ADS); assert r["label"] is None and r["look_for"] == SITE, r
r = step("d4", "Tap %s." % Q("Job Search Zambia: Jobs in Zambia"), None, BAR + ["Job Search Zambia: Jobs\u2026 [tap]"]); assert r["look_for"] is None, r
# Not in another app, not a short name (a button the page may hide), not what is on the screen under a longer name
r = step("e", "Tap %s." % Q("Send"), None); assert r["look_for"] is None, r
r = step("f", "Tap \"%s\"." % SITE, None, ["Chats [tap]", "Calls [tap]", "Updates [tap]", "Search [tap]"], path=("WhatsApp",), goal="Send a message"); assert r["look_for"] is None, r
r = step("g", "Tap \"%s\"." % SITE, None, BAR + ["Job Search Zambia: Jobs in Zambia - apply today [tap]"]); assert r["look_for"] is None, r
r = step("h", "Type \"jobs at a mining company\" in the search box.", None); assert r["look_for"] is None, r
for v in set(main.STAGED.values()):
    main._launch["live"][v] = time.time() - 25 * 3600
main._launch["live"]["1.27"] = time.time()
assert step("i", "Tap \"%s\" to open a real job site." % SITE, tester="")["look_for"] is None
assert "Skip ad" not in step("j", "These are ads. Scroll down.", tester="")["say"]    # the first fix is for everyone at once
main._launch["live"]["1.27"] = time.time() - 25 * 3600
assert step("k", "Tap \"%s\" to open a real job site." % SITE, tester="")["look_for"] == SITE
assert main.SERVER_VERSION >= "1.27"
print("a page with ads on it is not an ad; a result further down is scrolled to")
