# 28 Dec, the owner's decision: updates that do not touch the AI may go out without asking the real AI. Only those.
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ai_print as a
here = os.path.dirname(os.path.abspath(__file__)); read = lambda *p: open(os.path.join(here, *p), encoding="utf-8").read()
m, c, r = read("..", "main.py"), read("real_ai_cases.json"), read("..", "requirements.txt"); same = a.fingerprint(m, c, r)
# The version number and the helper's page: not the AI
assert a.fingerprint(re.sub(r'SERVER_VERSION = "[0-9.]+"', 'SERVER_VERSION = "9.99"', m), c, r) == same
assert a.fingerprint(m.replace("Tap what they should tap.", "Tap a button."), c, r) == same and "Tap what they should tap." in m
# Anything else is: a prompt, a rule, the model, its version, a case, a library, one more line of code
for old, new in ((re.search(r'PROMPT_VERSION = "[0-9]+"', m).group(0), 'PROMPT_VERSION = "999"'), ("def _one_action", "def _one_actions"), ("NEXT_SYSTEM", "NEXT_SYSTEMS"), ("claude-haiku", "claude-other"),
                 ("STAGED = {", 'STAGED = {"x": "1.0",'), ("_LIVE_IDLE, _LIVE_MAX = 15 * 60", "_LIVE_IDLE, _LIVE_MAX = 16 * 60")):
    assert old in m, old
    assert a.fingerprint(m.replace(old, new, 1), c, r) != same, "this touches the server's code, and was not seen: " + old
assert a.fingerprint(m + "\nx = 1\n", c, r) != same and a.fingerprint(m, c + " ", r) != same and a.fingerprint(m, c, r + "\nhttpx") != same
# Code cannot hide in the page: what comes after its closing quotes counts
end = m.index('"""', m.index('_LIVE_PAGE = """') + 16) + 3
assert a.fingerprint(m[:end] + "\nNEXT_SYSTEM = 'x'" + m[end:], c, r) != same
try:
    a.fingerprint(m[:end] + ' + ask()' + m[end:], c, r); raise SystemExit("a page made by code was taken for a page of words")
except ValueError: pass
# The check asks the real AI unless the fingerprint is the kept one, and is not sure without the file
kept = json.loads(read("ai_checked.json")); assert re.fullmatch("[0-9a-f]{64}", kept["fingerprint"]) and kept["server"]
a.KEPT = os.path.join(here, "no_such_file.json"); assert a.untouched() is False
s = read("real_ai_check.py"); assert s.index("if ai_print.untouched():") < s.index("import main\n")
print("only an update that leaves the AI as it was goes without the real AI")
