import os
os.environ.update(ADMIN_KEY="k")
import main

# The owner's phone, 14 Dec: on mobile data ScreenGuide said "Try again", and Chrome could not open Render's own website
# either ("dashboard.render.com refused to connect"), while GitHub reached the server fine. His mobile network refuses
# Render. The app now also reaches the server through a relay on Cloudflare. Everything through the relay comes from
# Cloudflare's one address, so the relay adds the phone's own address with a key only it and Render hold (RELAY_KEY);
# the per-network limits use that address only with the right key.


class Req:
    def __init__(self, headers): self.headers = headers; self.client = None


WORKER = "2a06:98c0:3600::103"   # the one address Cloudflare gives every relay request
PHONE = "41.216.0.9"


def relayed(key):
    return Req({"cf-connecting-ip": WORKER, "x-relay": "1", "x-relay-key": key, "x-relay-for": PHONE})


main.RELAY_KEY = "right"
assert main._ip(relayed("right")) == PHONE                                  # the relay, with the key: the phone's address
assert main._ip(relayed("wrong")) == WORKER                                 # anyone else claiming an address: ignored
assert main._ip(Req({"cf-connecting-ip": WORKER, "x-relay-for": PHONE})) == WORKER   # no key at all
assert main._ip(Req({"cf-connecting-ip": PHONE})) == PHONE                  # straight to Render: as before
assert main._ip(Req({"x-forwarded-for": PHONE + ", 10.0.0.1"})) == PHONE

main.RELAY_KEY = ""                                                          # no key set on Render: never trusted
assert main._ip(relayed("")) == WORKER
assert main._ip(relayed("right")) == WORKER

# many phones through the relay are not "one computer pretending to be many phones"
main.RELAY_KEY = "right"
main._ip_minute.clear(); main._ip_ids.clear()
for i in range(main.NEW_IDS_PER_IP_HOUR + 5):
    r = Req({"cf-connecting-ip": WORKER, "x-relay": "1", "x-relay-key": "right", "x-relay-for": "41.216.0.%d" % i,
             "x-install-id": "phone%d" % i})
    assert main._ip_check(r) == "", i
assert main.STATS["relayed"] == main.NEW_IDS_PER_IP_HOUR + 5            # counted for the report page

# without the key, the same phones look like one network (as before 1.15), and the limit still stops a flood
main.RELAY_KEY = ""
main._ip_minute.clear(); main._ip_ids.clear()
stopped = [main._ip_check(Req({"cf-connecting-ip": WORKER, "x-relay": "1", "x-install-id": "p%d" % i}))
           for i in range(main.NEW_IDS_PER_IP_HOUR + 5)]
assert any(stopped)

assert main.SERVER_VERSION >= "1.15"
print("v115 relay ok")
