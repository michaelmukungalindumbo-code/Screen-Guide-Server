import os, asyncio, json, time
os.environ.update(ADMIN_KEY="k")
import main
run = asyncio.run

# The owner's phone, 14 Dec, "How do I upload content on YouTube" (v0.150, mobile data through the relay). YouTube opened
# on a playing video with its playlist panel ("Mix - …", lengths 3:57, 3:42, 3:41). That is not the page with Share and
# Subscribe that #115 taught us (28 Nov), so it was not taken for a feed, and the picker rule replaced the helper's step
# with "Tap the video you want." After Help, the helper said "Tap “Minimize” to make it small": right. A screen with the
# video player's own buttons or a playing position ("2:30 / 3:58") is never the person's own picker. Staged.


class Msgs:
    def __init__(self, out): self.out = list(out)
    async def create(self, **kw):
        class U: input_tokens = 900; output_tokens = 40
        class B: type = "text"; text = self.out.pop(0)
        class M: content = [B()]; usage = U(); stop_reason = "end_turn"
        return M()
class Client:
    def __init__(self, out): self.messages = Msgs(out)


def ans(say, label=None):
    return json.dumps({"label": label, "say": say, "done": False, "x": None, "y": None, "look_for": None})


GOAL = "How do I upload content on YouTube"
# The screen in the recording ("…": other people's titles and channels, never kept)
PLAYER = ["Minimize [tap]", "Cast [tap]", "Subtitles [tap]", "Settings [tap]", "Previous video [tap]", "Play video [tap]",
          "Next video [tap]", "2:30 / 3:58 [text]", "Enter fullscreen [tap]", "… [text]", "Mixes are playlists YouTube makes for you [text]",
          "Close [tap]", "Loop playlist [tap]", "… [text]", "3:57 [text]", "Action menu [tap]", "… [text]", "3:42 [text]",
          "Action menu [tap]", "… [text]", "3:41 [text]", "Action menu [tap]"]
# YouTube's own picker after Create (#115's step 10): still a picker
PICKER = ["Video [selected]", "Short [tap]", "Live [tap]", "Close [tap]", "Settings [tap]", "Select more media [tap]",
          "0:04 [tap]", "0:06 [tap]", "0:13 [tap]", "0:21 [tap]", "0:09 [tap]", "0:14 [tap]"]


def step(outs, labels, tester="1", install="v117", told=("Tap “YouTube”.",)):
    main._claude_client = Client(outs)
    b = main.Next(goal=GOAL, labels=list(labels), lang="en", history=list(told))
    return run(main.next_step(b, x_app_token="tok", x_install_id=install, x_tester=tester))


assert main._player_screen(PLAYER) and not main._feed_screen(PLAYER)    # what #115's check missed
assert not main._player_screen(PICKER)

main.PAUSED_RULES.add("player_small")   # 1.24 answers here before the helper (test_v124): off, so 1.17's own rule is what is tested
# 1. The replay: the helper's own step on the player stands
for i, (label, say) in enumerate([("Close", "Tap “Close” to close the playlist."), (None, "Close the video first, then tap the + at the bottom."),
                                  ("Minimize", "Tap “Minimize” to make the video small.")]):
    r = step([ans(say, label)] * 2, PLAYER, install="v117a%d" % i)
    assert "the video you want" not in r["say"], (say, r)
    assert r["label"] == label, (say, r)
# 2. YouTube's own picker is still a picker
r = step([ans("Tap a video to upload it.")] * 2, PICKER, install="v117b", told=("Tap “Create”.",))
assert r["say"] == "Tap the video you want, or tap + if it is not here.", r
# 3. A playing position alone is enough; a length alone is not
assert main._PLAY_POS.match("2:30 / 3:58") and main._PLAY_POS.match("1:02:10/1:30:00") and not main._PLAY_POS.match("3:57")
# 4. Staged: before 24 quiet hours, other phones get the step as it was; after, the same as test phones
r = step([ans("Tap “Close” to close the playlist.", "Close")] * 2, PLAYER, tester="", install="v117c")
assert r["say"] == "Tap the video you want.", r
main._launch["live"][main.STAGED["player_not_gallery"]] = time.time() - 25 * 3600
r = step([ans("Tap “Close” to close the playlist.", "Close")] * 2, PLAYER, tester="", install="v117d")
assert "the video you want" not in r["say"], r

assert main.STAGED["player_not_gallery"] == "1.17" and main.SERVER_VERSION >= "1.17"
print("a playing video with its playlist is not a picker; YouTube's own picker still is")
