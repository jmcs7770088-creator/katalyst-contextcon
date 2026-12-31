#!/usr/bin/env python3
"""v2.88 messenger Rosetta recall demo. Built by Johnnie Raymond Hammons Jr.
Hold a piece once, then recall it exact from a tiny seed. Also shows a
brand-new piece travelling as a full messenger packet (not tiny)."""
import hashlib
from katalyst_messenger import HeldMessengerStore, messenger_encode, messenger_decode
PIECE=(b"Katalyst memory with judgment: nothing becomes fact without the anchor. "
 b"Constants Omega_G 0.835102, zeta_H 0.001756 exactly, Lambda 0.164898. "
 b"The messenger character carries the package; the rider carries order; "
 b"the Rosetta watcher writes the reading key. Not a guess, never learned "
 b"from an API voice. ")*40
def main():
    store=HeldMessengerStore(); seed=store.hold(PIECE)
    back=store.recall(seed)
    print("held piece bytes:",len(PIECE)); print("recall seed bytes:",len(seed))
    print("seed:",seed.decode()); print("exact recall:",back==PIECE,
          hashlib.sha256(back).hexdigest()[:16])
    packet,key,stats=messenger_encode(PIECE)
    print("brand-new messenger packet bytes:",len(packet),
          "exact:",messenger_decode(packet)==PIECE,stats)
    assert back==PIECE and messenger_decode(packet)==PIECE
if __name__=="__main__": main()
