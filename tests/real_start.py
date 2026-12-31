# Starts the server with the real libraries (not the stand-ins in tests/stubs) and opens a few pages, so a change that
# only breaks on Render (an import, a startup or shutdown hook, a page) is caught before it is deployed. No AI is called.
from fastapi.testclient import TestClient
import main

with TestClient(main.app) as c:   # runs the startup and shutdown hooks too
    assert c.get("/health").json() == {"ok": True}
    assert c.get("/version").json()["server"] == main.SERVER_VERSION
    r = c.get("/admin/report", params={"key": "ci"})
    assert r.status_code == 200 and "Real users" in r.text and "Launch Bay" in r.text, r.text[:300]
    r = c.post("/event", json={"event": "start", "guide": "ai"}, headers={"x-app-token": "ci", "x-install-id": "ci-phone"})
    assert r.status_code == 200 and r.json() == {"ok": True}, r.text
    assert main._counts[main._today()]["guides"]["start"] == 1
    assert c.get("/privacy").status_code == 200
    # 0.99 Status: post, list, look, get, report and remove, through the real web framework
    h, v = {"x-app-token": "ci", "x-install-id": "ci-maker"}, {"x-app-token": "ci", "x-install-id": "ci-viewer"}
    r = c.post("/status", json={"title": "Turn on the torch", "steps": [{"m": ["Torch"], "s": {"en": "Tap “Torch”."}}]}, headers=h)
    assert r.status_code == 200, r.text
    sid = r.json()["id"]
    assert c.get("/status", headers=v).json()["items"][0]["id"] == sid
    assert c.get("/status/" + sid, headers=v).json()["says"] == ["Tap “Torch”."]
    assert c.post("/status/%s/get" % sid, headers=v).json()["steps"][0]["m"] == ["Torch"]
    # 1.28.7: views and likes
    assert c.post("/likes/%s/seen" % sid, headers=v).status_code == 200 and c.post("/likes/%s" % sid, json={"on": True}, headers=v).json()["likes"] == 1
    assert c.get("/likes", headers=h).json()["items"][0]["views"] == 1 and "views" not in c.get("/likes", headers=v).json()["items"][0]
    assert c.post("/status/%s/report" % sid, json={"why": "test"}, headers=v).json() == {"ok": True}
    assert c.post("/status/%s/remove" % sid, headers=v).status_code == 403
    assert c.post("/status/%s/remove" % sid, headers=h).json() == {"ok": True}
    assert c.post("/status", json={"title": "Send money", "steps": [{"m": ["Send money"], "s": {"en": "x"}}]}, headers=h).status_code == 400
    # 1.28.3 Live help, the whole way through the real web framework: the phone, the helper's browser, a picture, a point, the end
    import base64, time
    jpg = b"\xff\xd8\xff" + bytes(range(256)) * 200
    live = c.post("/live/start", headers=h).json(); at = "/live/" + live["id"]; page = c.get(at)
    assert page.status_code == 200 and "Help on their phone (ScreenGuide)" in page.text and live["id"] in page.text
    # 1.28.5 (their answers, what is on their screen, whether they speak now): four more things in the same answer
    assert c.get(at + "/view").json() == {"v": 0, "screen": None, "phone_ago": 0, "pic": 0, "answers": [], "answer": 0, "shown": 0, "speaking": 0}
    body = {"key": live["key"], "screen": {"app": "Clock", "ratio": 2, "items": [{"t": "Alarm", "k": "tap", "x": 0.1, "y": 0.1, "w": 0.2, "h": 0.1}]}, "pic": base64.b64encode(jpg).decode()}
    r = c.post(at + "/screen", json=body, headers=h); assert r.status_code == 200 and r.json() == {"point": None, "helper": True}, r.text
    seen = c.get(at + "/view").json(); assert seen["pic"] == 1 and seen["screen"]["items"][0]["t"] == "Alarm"
    r = c.get(at + "/pic/1"); assert r.status_code == 200 and r.content == jpg and r.headers["content-type"] == "image/jpeg" and r.headers["cache-control"] == "no-store"
    assert c.post(at + "/point", json={"x": 0.5, "y": 0.8, "w": 0.1, "h": 0.05, "label": "", "say": "", "spot": True}).status_code == 200
    r = c.post(at + "/screen", json={"key": live["key"], "last_point": 0}, headers=h).json(); assert r["point"]["spot"] is True and r["point"]["x"] == 0.5
    # 1.28.4: the line stays open until there is something new, for both sides
    t0 = time.time(); r = c.get(at + "/view", params={"v": 1, "wait": 0.4}).json(); assert r["screen"] is None and r["v"] == 1 and 0.3 < time.time() - t0 < 3
    t0 = time.time(); r = c.post(at + "/screen", json={"key": live["key"], "last_point": 1, "wait": 0.4}, headers=h).json(); assert r == {"point": None, "helper": True} and 0.3 < time.time() - t0 < 3
    t0 = time.time(); assert c.get(at + "/view", params={"v": 0, "wait": 5}).json()["v"] == 1 and time.time() - t0 < 1
    assert c.get(at + "/pic/7").status_code == 404 and c.get(at + "/pic/x").status_code == 422 and c.get("/live/none/pic/1").status_code == 404
    # 1.28.5: they answer, with one tap or a voice note; the helper speaks too
    m4a = b"\x00\x00\x00\x20ftypM4A " + bytes(range(256)) * 20
    assert c.post(at + "/answer", json={"key": live["key"], "voice": base64.b64encode(m4a).decode()}, headers=h).json() == {"ok": True}
    w = c.get(at + "/view", params={"v": 1, "a": 0, "sh": 0, "sp": 0}).json(); r = c.get(at + "/voice/%d" % w["answers"][0]["voice"]); assert r.content == m4a and r.headers["content-type"] == "audio/mp4"
    assert c.post(at + "/point", json={"voice": base64.b64encode(m4a).decode()}).status_code == 200 and c.post(at + "/point", json={"voice": "eA=="}).status_code == 400
    # 1.30.0, a weak network: the picture comes with the answer, our own ring needs no new one, a tap sent twice is one tap, and the helper closes the page
    w = c.get(at + "/view", params={"v": 0, "p": 0}).json(); assert base64.b64decode(w["img"].split(",")[1]) == jpg and w["img"].startswith("data:image/jpeg;base64,") and w["from"] == 1
    assert c.post(at + "/screen", json={"key": live["key"], "screen": body["screen"], "same": True, "seq": 2, "took": 5000}, headers=h).json()["helper"] is True
    w = c.get(at + "/view", params={"v": 1, "p": 1}).json(); assert (w["v"], w["pic"], w["img"], w["slow"]) == (2, 2, "", 1)
    two = [c.post(at + "/point", json={"x": 0.5, "y": 0.8, "w": 0.1, "h": 0.05, "cid": "a1"}).json()["id"] for _ in range(2)]; assert two[0] == two[1]
    assert c.post(at + "/left").json() == {"ok": True} and c.post(at + "/screen", json={"key": live["key"], "last_point": two[0]}, headers=h).json()["helper"] is False
    assert c.post(at + "/screen", json={**body, "key": "wrong"}, headers=h).status_code == 403
    c.post(at + "/screen", json={"key": live["key"], "screen": {"private": True, "app": "a bank"}}, headers=h); assert c.get(at + "/pic/1").status_code == 404 and c.get(at + "/view").json()["pic"] == 0
    c.post(at + "/end", json={"key": live["key"]}, headers=h); assert c.get(at + "/view").status_code == 404 and c.get(at).status_code == 404
print("the server starts with the real libraries")
