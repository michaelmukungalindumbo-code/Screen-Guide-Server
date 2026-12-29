# 1.28.6 (29 Dec, the owner, with a red ring on it: "the mic icon ... it's different from the one on the card"): the helper's page has ScreenGuide's own drawings
import re, main
page = main._LIVE_PAGE
odd = [c for c in page if ord(c) >= 0x1F000 or c in "▶✕➤☰⌂▦✎⚙＋↗↻◉○⋮←"]; assert not odd, "an emoji, which every phone draws in its own way: %s" % odd
icons = dict(re.findall(r'(\w+): "(M[^"]*)"', re.search(r"const I = \{(.*?)\};", page, re.S).group(1)))
used = set(re.findall(r'/i, "(\w+)"\]', page)) | set(re.findall(r'ico\("(\w+)"\)', page)) | {"edit", "on", "off", "dot"}; assert used <= set(icons) and len(used) >= 24, used - set(icons)
assert set(icons) == used, "drawn but not used: %s" % (set(icons) - used)
for n, d in icons.items(): assert re.fullmatch(r"[MmLlHhVvAaQqZz0-9 .,-]+", d), n
assert icons["mic"].startswith("M12 2.5a3 3 0 0 1 3 3V11") and "M18.5 11a6.5 6.5" in icons["mic"], "the app's microphone (IconView)"
assert 'aria-label="Speak to them"' in page and 'aria-label="Close"' in page, "a drawing has a name for a screen reader"
print("the helper's page has ScreenGuide's own drawings, no emoji")
