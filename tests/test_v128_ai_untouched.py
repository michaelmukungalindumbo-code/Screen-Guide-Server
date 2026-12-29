# 28 Dec, the owner's decision: updates that do not touch the AI may go out without asking the real AI. Only those.
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_print as a
here = os.path.dirname(os.path.abspath(__file__)); read = lambda *p: open(os.path.join(here, *p), encoding="utf-8").read()
m, c, r = read("..", "main.py"), read("real_ai_cases.json"), read("..", "requirements.txt"); same = a.fingerprint(m, c, r)
# The version number, live help and the privacy page's words: not the AI
assert a.fingerprint(re.sub(r'SERVER_VERSION = "[0-9.]+"', 'SERVER_VERSION = "9.99"', m), c, r) == same
assert a.fingerprint(m.replace("Tap what they should tap.", "Tap a button."), c, r) == same and "Tap what they should tap." in m
for old, new in (("_LIVE_IDLE, _LIVE_MAX = 15 * 60", "_LIVE_IDLE, _LIVE_MAX = 16 * 60"), ('if len(q) >= 40:\n        raise HTTPException(429, "Slow down', 'if len(q) >= 50:\n        raise HTTPException(429, "Slow down'), ("It never taps or types for you.</p>", "It never taps for you.</p>")):
    assert m.count(old) == 1, old
    assert a.fingerprint(m.replace(old, new), c, r) == same, old
# Anything else is: a prompt, a rule, the model, its version, a case, a library, one more line of code
for old, new in ((re.search(r'PROMPT_VERSION = "[0-9]+"', m).group(0), 'PROMPT_VERSION = "999"'), ("def _one_action", "def _one_actions"), ("NEXT_SYSTEM", "NEXT_SYSTEMS"), ("claude-haiku", "claude-other"),
                 ("STAGED = {", 'STAGED = {"x": "1.0",')):
    assert old in m, old
    assert a.fingerprint(m.replace(old, new, 1), c, r) != same, "this touches the server's code, and was not seen: " + old
assert a.fingerprint(m + "\nx = 1\n", c, r) != same and a.fingerprint(m, c + " ", r) != same and a.fingerprint(m, c, r + "\nhttpx") != same
# Nothing of the AI can hide in live help or in the privacy page (29 Dec, when live help got pictures: its code is left out now, so it must be
# seen to be on its own). Each of these makes the whole server count again.
def refused(changed, why):
    assert changed != m, "nothing changed: " + why
    try: a.fingerprint(changed, c, r)
    except ValueError: return
    raise SystemExit("this was taken for live help only: " + why)
end = "\n" + a.END; inside = lambda code: m.replace(end, "\n" + code + end, 1)
refused(inside("NEXT_SYSTEM = 'x'"), "a prompt"); refused(inside("NEXT_SYSTEM += 'x'"), "a longer prompt"); refused(inside("settings.APP_TOKEN = 'x'"), "a setting")
refused(inside("def _one_action(*a): pass"), "a rule by its name"); refused(inside("print('x')"), "code that runs at the start"); refused(inside("_live_x, NEXT_SYSTEM = 1, 'x'"), "two names at once")
refused(inside("def _live_x():\n    global NEXT_SYSTEM\n    NEXT_SYSTEM = 'x'"), "a prompt set later"); refused(inside("def _live_x():\n    return NEXT_SYSTEM"), "it reads a prompt")
refused(inside("async def _live_x():\n    return await _ai_text('x')"), "it asks an AI"); refused(inside("def _live_x():\n    import main"), "an import"); refused(inside("def _live_x():\n    from settings import settings"), "the keys")
refused(inside("def _live_x():\n    exec('NEXT_SYSTEM = 1')"), "code made of words"); refused(inside("def _live_x(s):\n    s.y = 1"), "it sets something of another"); refused(inside("def _live_x():\n    app.state = 1"), "it changes the server")
refused(inside("@app.get('/next')\nasync def live_x(): return 1"), "another address"); refused(inside("lively = 1"), "a name that only looks like it")
refused(m + "\n_x = _live_picture\n", "the rest of the server uses live help"); refused(m + "\n_x = globals()['LIVE']\n", "and by its name")
refused(m.replace(end, "\n", 1), "no end"); refused(m.replace("\n" + a.START, "\n# ---- Live: ", 1), "no start"); refused(inside(a.END), "two ends")
# The likes (1.28.7) in the same way, and they may write only in their own drawer
assert a.fingerprint(m.replace("_LIKE_KEEP = 5000", "_LIKE_KEEP = 6000"), c, r) == same and "_LIKE_KEEP = 5000" in m
lend = "\n" + a.LIKES_END; inlikes = lambda code: m.replace(lend, "\n" + code + lend, 1)
refused(inlikes("NEXT_SYSTEM = 'x'"), "a prompt"); refused(inlikes("def _like_x():\n    return NEXT_SYSTEM"), "it reads a prompt"); refused(inlikes("async def _like_x():\n    return await _ai_text('x')"), "it asks an AI")
refused(inlikes("@app.post('/ask')\nasync def like_x(): return 1"), "another address"); refused(inlikes("def _live_x(): pass"), "a name of live help"); refused(inlikes("print('x')"), "code that runs at the start")
for how in ('_gdb(_store.kv_put, "learned", "x", {})', '_gdb(_store.kv_put, "status", "x", {})', '_gdb(_store.kv_delete, "guide", "x")', '_gdb(_store.kv_put, sid, "x", {})', '_gdb(_store.save, "likes")'):
    refused(inlikes("async def _like_x(sid):\n    await " + how), "it writes in another drawer: " + how)
refused(inlikes("def _like_x():\n    return _store"), "the store itself"); refused(inlikes("def _like_x():\n    _store.kv_put('learned', 'x', {})"), "the store with no gate")
refused(m + "\n_x = like_list\n", "the rest of the server uses the likes"); refused(m.replace(lend, "\n", 1), "no end of the likes"); refused(m.replace(end, "\ndef _live_x():\n    return like_list" + end, 1), "live help uses the likes")
page = m.index('"""', m.index("<h1>ScreenGuide privacy policy</h1>")) + 3
assert a.fingerprint(m[:page] + "\n    global NEXT_SYSTEM; NEXT_SYSTEM = 'x'" + m[page:], c, r) != same, "code after the words of the privacy page"
# The check asks the real AI unless the fingerprint is the kept one, and is not sure without the file
kept = json.loads(read("ai_checked.json")); assert re.fullmatch("[0-9a-f]{64}", kept["fingerprint"]) and kept["server"]
a.KEPT = os.path.join(here, "no_such_file.json"); assert a.untouched() is False
s = read("real_ai_check.py"); assert s.index("if ai_print.untouched():") < s.index("import main\n")
print("only an update that leaves the AI as it was goes without the real AI")
