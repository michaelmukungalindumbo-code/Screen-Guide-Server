# 1.28.2 (29 Dec, the owner's tablet): the helper's page showed a contact's whole number, spelled out digit by digit for screen readers
# ("Voice call, + 1 2 3 ..."). The page's own rule for it, run as the browser runs it. All numbers here are invented.
import json, re, shutil, subprocess, sys, main
js = main._LIVE_PAGE.split("<script>")[1].split("</script>")[0]
rule = js[js.index("const dots ="):js.index("const name = ")] + js[js.index("const short ="):js.index(", some = ")] + ";"
assert "(?<" not in js, "older browsers cannot read a page with a look-behind in it, and would show nothing at all"
assert "it.n = words(it.t" in js and "label: it.t" in js, "shown hidden; sent back as the phone named it, so an older app still finds the button"
node = shutil.which("node")
if not node: print("no node here: the rule was only read"); sys.exit()
def ask(words): return json.loads(subprocess.run([node, "-e", rule + "console.log(JSON.stringify(" + json.dumps(words) + ".map(t => [words(t), short(words(t))])))"], capture_output=True, text=True, check=True).stdout)
hidden = ["Voice call, + 1 2 3 4 5 6 7 8 9 0 1 2", "Phone + 1 2 3 4 5 6 7 8 9 0 1 2, Double tap to call.", "+123 45 6789012", "0123 456 789", "0123-456-789", "(012) 345 6789", "01\u00a023\u00a045\u00a067\u00a089", "012.345.6789", "code 123 456", "PIN 1234"]
for w, (full, name) in zip(hidden, ask(hidden)): assert "\u2022\u2022\u2022\u2022" in full and not re.search(r"\d", full), (w, full)
assert ask(hidden)[0] == ["Voice call, + \u2022\u2022\u2022\u2022", "Voice call"] and ask(hidden)[1][1] == "Phone" and ask(hidden)[2][1].startswith("+\u2022")
same = ["Page 1 of 2", "18:51", "24\u00b0", "3 new messages", "12.5 GB of 64 GB", "28/12 18:51", "Android 14", "Settings", "Double tap to like"]
assert [a for a, _ in ask(same)] == same
assert [a for a, _ in ask(["2026-12-29, no events", "December, 2026, Double tap to go to another date", "Folder:"])] == ["\u2022\u2022\u2022\u2022-12-29, no events", "December, \u2022\u2022\u2022\u2022", "Folder"]
print("no number on the helper's page ok")
