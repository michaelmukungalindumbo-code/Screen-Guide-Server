import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
run = asyncio.run
Q = lambda w: "\u201c%s\u201d" % w

# The owner's phone, 24 Dec, app 0.164, server 1.28: "how do I delete it" (a WhatsApp group). The guide said "Tap the three dots", then
# "tap Export chat", then "Tap WhatsApp" on the phone's share page, and he was on WhatsApp's "Send to...": one tap from sending the
# chat to somebody. At "Delete this group?" it said "Read the words on the screen carefully.", with nothing pointed at, and he
# waited ten seconds twice. The words of the screens are his phone's; names are left out.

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


def ans(say, label=None, look=None, done=False): return json.dumps({"label": label, "say": say, "done": done, "x": None, "y": None, "look_for": look})


GOAL = "Delete a WhatsApp group for parents"
CHATS = ["Camera [tap]", "More options [tap]", "Ask Meta AI or Search [tap]", "All [selected]", "Unread [tap]", "Favorites [tap]", "Groups [tap]", "\u2026 [text]", "Add members to start chatting [text]",
         "New chat [tap]", "Chats [selected]", "Updates [tap]", "Communities [tap]", "Calls [tap]"]
HELD = ["Done [tap]", "1 [text]", "Pin chat [tap]", "Delete chat [tap]", "Mute notifications [tap]", "Archive chat [tap]", "More options [tap]"] + CHATS[3:]
CHAT = ["Navigate up [tap]", "\u2026 [text]", "tap here for group info [text]", "Video call [tap]", "More options [tap]", "You created this group [text]", "Group \u00b7 Only you [text]", "Edit [tap]",
        "Add members [tap]", "Invite via link or QR code [tap]", "Message [tap]", "Voice message [tap]"]
INFO = ["Back [tap]", "QR code [tap]", "More options [tap]", "\u2026 [text]", "Group \u00b7 1 member [text]", "Add group description [tap]", "Call [tap]", "Status [tap]", "Share [tap]", "Search [tap]",
        "Members [selected]", "Settings [tap]", "1 member [text]", "Add members [tap]", "You [tap]", "Group Admin [text]", "View member changes [tap]", "Settings [text]", "Group permissions [tap]"]
MENU = ["Add members [tap]", "Edit name [tap]", "Edit description [tap]", "Group permissions [tap]", "Create a similar group [tap]", "Add group to a community [tap]", "Export chat [tap]"]
SETS = ["Back [tap]", "\u2026 [text]", "Members [tap]", "Settings [selected]", "Group permissions [tap]", "Notifications [tap]", "All [text]", "Group reactions [tap]", "Media visibility [tap]", "Encryption [tap]",
        "Disappearing messages [tap]", "Off [text]", "Chat lock [switch off]", "Restricted chat [tap]"]
LOW = ["Back [tap]", "Members [tap]", "Settings [selected]", "Create a similar group [tap]", "Add to Favorites [tap]", "Add to list [tap]", "Export chat [tap]", "Clear chat [tap]", "Leave group [tap]", "Report group [tap]"]
SURE = ["Leave group: \"\u2026\"? [text]", "Only admins are notified when you leave a group. [text]", "Report group [switch off]", "Learn more [tap]", "Leave group [tap]", "Cancel [tap]", "Leave and delete for me [tap]"]
BUSY = ["Removing\u2026 [text]", "Please wait a moment [text]"]
DEL = ["Delete this group? [text]", "Cancel [tap]", "Delete group [tap]"]
LEFT = ["Back [tap]", "You're no longer a member of this group [text]", "Add to Favorites [tap]", "Export chat [tap]", "Clear chat [tap]", "Delete group [tap]", "Report group [tap]"]
SHARE = ["Sharing 1 File [text]", "\u2026 [text]", "Quick Share [tap]", "WhatsApp [tap]", "Claude [tap]", "Gmail [tap]", "All Apps [text]"]
SENDTO = ["Back [tap]", "Send to\u2026 [text]", "New group [tap]", "Search [tap]", "Frequently contacted [text]", "\u2026 [tap]", "Recent chats [text]"]
WRONG = ("Look for the three dots menu options, and tap Export chat.", "Export chat")
PATH = ["Home screen", "WhatsApp"]


def step(i, labels, told, out=(WRONG,), goal=GOAL, tester="1", path=PATH, **kw):
    calls.clear()
    main._claude_client = Client([ans(*o) for o in out])
    r = run(main.next_step(main.Next(goal=goal, labels=list(labels), history=list(told), path=list(path), **kw), x_app_token="tok", x_install_id=i, x_tester=tester))
    if told is not None and (not told or told[-1] != r["say"]):
        told.append(r["say"])
    r["asked"] = len(calls)
    return r


# 1. The whole way, page by page as on his phone: right, at once, no AI, and nothing for the watcher to flash red about
told = ["Tap %s." % Q("WhatsApp")]
way = [(CHATS, None, "Tap the group you want to delete."), (CHAT, "tap here for group info", "Tap the group\u2019s name."), (INFO, "Settings", "Tap %s." % Q("Settings")),
       (SETS, None, "Scroll down to find %s." % Q("Leave group")), (LOW, "Leave group", "Tap %s." % Q("Leave group")),
       (SURE, "Leave and delete for me", "If you are sure, tap %s." % Q("Leave and delete for me")), (BUSY, None, main._BUSY_SAY),
       (DEL, "Delete group", "If you are sure, tap %s." % Q("Delete group"))]
for labels, label, say in way:
    r = step("a", labels, told, tapped=True)
    assert (r["label"], r["say"], r["done"], r["asked"], r["watch"]) == (label, say, False, 0, 0), (say, r)
    assert r["look_for"] == ("Leave group" if labels is SETS else None) and not r["need_picture"], r
r = step("a", CHATS[:7] + CHATS[9:], told, tapped=True)
assert r["done"] and r["asked"] == 0 and r["say"] == "Done. You left the group, and it is gone from your phone.", r

# 2. The rest of what happened to him
r = step("b", HELD, ["Tap the group you want to delete."], note="They pressed and held something.")
assert r["label"] == "Done" and r["say"].startswith("Tap the back arrow") and r["asked"] == 0, r        # he pressed and held it
r = step("c", MENU, ["Tap the three dots."])
assert r["label"] is None and "not in this menu" in r["say"] and r["asked"] == 0, r                         # its three dots: not there
for page in (SHARE, SENDTO):
    r = step("d", page, ["Tap Export chat."], out=[("Tap WhatsApp to go back to your chats.", "WhatsApp")])
    assert r["label"] in (None, "Back") and "sends things to other people" in r["say"] and r["asked"] == 0 and r["watch"] == 0, r
r = step("e", LEFT, ["Tap %s." % Q("Leave group")])
assert r["label"] == "Delete group", r
# Other people's phones say Exit; others stay in the group; leaving is not deleting
r = step("f", ["Exit \"\u2026\" group? [text]", "Cancel [tap]", "Exit group [tap]", "Exit and delete for me [tap]"], [])
assert r["label"] == "Exit and delete for me", r
t = []
for page in ([l.replace("1 member", "24 members") for l in INFO], DEL):
    step("g", page, t, tapped=True)
r = step("g", CHATS, t, tapped=True)
assert r["done"] and r["say"].endswith("The other members still have it."), r
r = step("h", SURE, [], goal="How do I leave a WhatsApp group")
assert r["label"] == "Leave group", r
r = step("h", LEFT, ["If you are sure, tap %s." % Q("Leave group")], goal="How do I leave a WhatsApp group")
assert r["done"] and "left the group" in r["say"], r
# Not seen to be tapped: never "done" by itself. The AI looks.
r = step("k", CHATS, ["If you are sure, tap %s." % Q("Delete group")], out=[("Tap the group you want to delete.", None)])
assert r["asked"] >= 1 and not r["done"], r

# 3. Not this road: other goals, other apps, Help. The AI answers.
for kw in (dict(goal="Remove a member from my WhatsApp group"), dict(goal="Delete a message in a WhatsApp group"), dict(goal="Delete a group in Telegram", path=["Home screen", "Telegram"]),
           dict(goal="Make a WhatsApp group for parents"), dict(stuck=True), dict(note="I tapped it and nothing happened")):
    r = step("n%s" % hash(str(kw)), CHATS, ["Tap %s." % Q("WhatsApp")], out=[("Tap %s." % Q("New chat"), "New chat")], **kw)
    assert r["asked"] >= 1 and r["label"] == "New chat", (kw, r)

# 4. Export chat, Clear chat, Report, Block: never ringed when the goal has nothing to do with it; asked once more by the stronger AI, told why
PAGE = ["Back [tap]", "Contact info [text]", "Media visibility [tap]", "Encryption [tap]", "Export chat [tap]", "Clear chat [tap]", "Block [tap]", "Report [tap]", "Edit [tap]"]
r = step("p", PAGE, [], goal="Change my friend's name in WhatsApp", out=[WRONG, ("Tap %s." % Q("Edit"), "Edit")])
assert r["label"] == "Edit" and r["asked"] == 2 and "did not ask for" in str(calls[-1]["messages"]) and calls[-1]["model"] == main.STRONG_MODEL, r
r = step("q", PAGE, [], goal="Change my friend's name in WhatsApp", out=[WRONG])
assert r["label"] is None and "Export" not in r["say"], r
for goal, b in (("Save my chat with the school as a file", "Export chat"), ("Block a number on WhatsApp", "Block"), ("Report a scam on WhatsApp", "Report"), ("WhatsApp is full, free up space", "Clear chat")):
    r = step("r" + b, PAGE, [], goal=goal, out=[("Tap %s." % Q(b), b)])
    assert r["label"] == b, (goal, r)
# The share page stays right when they want to send or save something
r = step("s", SHARE, [], goal="Send my photo to my sister", out=[("Tap %s." % Q("WhatsApp"), "WhatsApp")])
assert r["label"] == "WhatsApp", r

# 5. "Delete ...?" in any app, when deleting is the goal
for goal, box, b in (("Delete a photo", ["Move to trash? [text]", "Cancel [tap]", "Move to trash [tap]"], "Move to trash"),
                     ("Delete an alarm", ["Delete this alarm? [text]", "It will not ring again. [text]", "Cancel [tap]", "Delete [tap]"], "Delete"),
                     ("Uninstall a game", ["Do you want to uninstall this app? [text]", "Cancel [tap]", "OK [tap]"], "OK")):
    r = step("t" + b + goal, box, [], goal=goal, path=["Home screen", "Photos"])
    assert r["label"] == b and r["say"] == "If you are sure, tap %s." % Q(b) and r["asked"] == 0, (goal, r)
for goal, box in (("Delete a photo", ["Delete all 240 photos? [text]", "Cancel [tap]", "Delete [tap]"]), ("Delete a message", ["Delete message? [text]", "Delete for everyone [tap]", "Delete for me [tap]", "Cancel [tap]"]),
                  ("Delete an email", ["Delete your account? [text]", "Cancel [tap]", "Delete [tap]"]), ("Change my ringtone", ["Delete this sound? [text]", "Cancel [tap]", "Delete [tap]"])):
    r = step("u" + goal, box, [], goal=goal, path=["Home screen", "Photos"], out=[("Tap %s." % Q("Cancel"), "Cancel")])
    assert r["asked"] >= 1 and r["label"] == "Cancel", (goal, r)

# 6. Everyone else gets all this after a quiet day
for v in set(main.STAGED.values()):
    main._launch["live"][v] = time.time() - 25 * 3600
main._launch["live"]["1.29"] = time.time()
assert step("z", CHATS, [], tester="", out=[("Tap %s." % Q("New chat"), "New chat")])["label"] == "New chat"
main._launch["live"]["1.29"] = time.time() - 25 * 3600
assert step("z2", CHATS, [], tester="")["say"] == "Tap the group you want to delete."
assert main.SERVER_VERSION >= "1.29"
print("leaving or deleting a WhatsApp group has its steps ready; never Export chat or the share page; the last box names its button")
