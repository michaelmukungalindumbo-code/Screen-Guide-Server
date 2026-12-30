# 1.28.9 (the owner, 30 Dec: live help as an app of its own, TapThere): the helper's page names the app the other person has
import asyncio, main
run = asyncio.run
def start(app=None, who="tt"): return run(main.live_start(main.LiveStart(app=app) if app is not None else None, x_app_token="tok", x_install_id=who))
def page(s): return run(main.live_page(s["id"])).body
# An app that says nothing, and any other word: ScreenGuide, as before
for app in (None, "", "ScreenGuide", "<script>alert(1)</script>"):
    p = page(start(app, "old%s" % app)); assert "<title>Help on their phone (ScreenGuide)</title>" in p and "They are still in ScreenGuide" in p and "alert(1)" not in p, app
s = start("TapThere"); p = page(s)
assert "<title>Help on their phone (TapThere)</title>" in p and 'screen.app === "TapThere"' in p and "They are still in TapThere" in p and "ScreenGuide" not in p
# Two at the same time: each its own
assert "ScreenGuide" in page(start(None, "other")) and "ScreenGuide" not in page(s)
# The end says no app's name
end = run(main.live_page("nothere")).body; assert "Ask them to start it again and send you a new link." in end and "ScreenGuide" not in end
# TapThere's own privacy page is a page, and not a help that has ended
w = run(main.live_privacy()).body
for x in ("TapThere privacy policy", "never taps or types for you", "They stay on your phone", "no ads", "inside a photo", "Anyone who opens the link"): assert x in w, x
assert w.count("ScreenGuide") == 1 and 'href="/privacy"' in w and "__" not in w and "\u2014" not in w
src = open(main.__file__, encoding="utf-8").read(); assert src.index('"/live/privacy"') < src.index('@app.get("/live/{lid}", '), "asked for first"
print("TapThere's helper page ok")
