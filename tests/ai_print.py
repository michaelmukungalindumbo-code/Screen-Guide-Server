# Does an update touch the AI? (28 Dec 2026, the owner: "Go ahead", asked whether updates that do not touch the AI may go out without the
# check by the real AI, which needs credit.) The fingerprint is of the whole server (main.py), its libraries and the real-AI cases, with
# only two things left out: the server's version number, and the web page that a helper sees in live help (words and drawing, no AI).
# Anything else that changes, a prompt, a rule, one letter of a comment, gives another fingerprint, and then the real AI is asked.
# tests/ai_checked.json holds the fingerprint of the last server that passed the check by the real AI. After a server that changes the AI
# has passed, put its new fingerprint there: python3 tests/ai_print.py
import hashlib, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
KEPT = os.path.join(HERE, "ai_checked.json")


def without(main: str) -> str:
    """main.py without the version number and without the helper's page (and the comment lines right above it)."""
    main, v = re.subn(r'^SERVER_VERSION = "[0-9.]+"$', "", main, flags=re.M)
    main, p = re.subn(r'^(?:#[^\n]*\n)*_LIVE_PAGE = """(?:(?!""").)*"""$', "", main, flags=re.M | re.S)
    if v != 1 or p != 1:
        raise ValueError("main.py has another shape now: %d version numbers, %d helper's pages" % (v, p))
    return main


def fingerprint(main: str, cases: str, libraries: str) -> str:
    return hashlib.sha256("\0".join([without(main), cases, libraries]).encode("utf-8")).hexdigest()


def now() -> str:
    def read(*p): return open(os.path.join(HERE, *p), encoding="utf-8").read()
    return fingerprint(read("..", "main.py"), read("real_ai_cases.json"), read("..", "requirements.txt"))


def untouched() -> bool:
    try:
        return now() == json.load(open(KEPT, encoding="utf-8"))["fingerprint"]
    except (OSError, ValueError, KeyError):
        return False   # not sure: ask the real AI


if __name__ == "__main__":
    print(json.dumps({"server": re.search(r'^SERVER_VERSION = "([0-9.]+)"$', open(os.path.join(HERE, "..", "main.py"), encoding="utf-8").read(), re.M).group(1), "fingerprint": now()}))
