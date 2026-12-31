#!/usr/bin/env python3
"""
Rosetta symbolism messenger — Built by Johnnie Raymond Hammons Jr.

Johnnie's redirect: instead of a normal watcher, make the watcher a
Rosetta — it codes the exact thing into symbolism. So the watcher does
not hand raw bytes to a generic codec first. It reads the data as
meaning-bearing tokens and writes each one as a symbolism codon:

- A token seen before becomes its codon (a small glyph id the shared
  Rosetta codebook builds the same way on both sides, in the same
  order, so no dictionary has to be sent).
- A token never seen becomes a new codon, taught once, literal.
- Exact fact slots are NEVER guessed and never folded into a concept:
  numbers, capitalized names, and negations ride verbatim every time,
  flagged as fact slots, so 0.835102 can never come back 0.835103 and
  "not" can never vanish into a concept.
- The Rider then orders the codon stream blocks along a seeded path,
  the Messenger carries the glyphs, and the receiving Rosetta watcher
  un-rides, reads codons back to tokens, and sha256-verifies exact.

Honest lanes measured by the test script:
  A symbolism raw   — codon stream as-is, no generic codec under it.
  B symbolism packed— codon stream entropy-packed (bz2/lzma), the fair
                      "sent" number against Hutter best.
  C meaning only    — concept codons + fact slots, surface dropped;
                      rebuild is a meaning skeleton, NOT exact prose.
  D held recall     — both copies already hold the piece; seed only.

The symbolism is the coding. Packing only squeezes the codon stream;
it does not invent the codons. Decoder/codebook size is reported and
counts under Hutter rules.
"""
import bz2, hashlib, json, lzma, random, re, struct

MAGIC = b"ROS1"
NEGATIONS = {b"not", b"no", b"never", b"none", b"cannot", b"can't",
             b"won't", b"don't", b"isn't", b"aren't", b"wasn't",
             b"weren't", b"without", b"nor", b"neither"}
TOKEN_RE = re.compile(
    rb"<[^>]{1,80}>"                       # markup tag = one symbol
    rb"|\[\[|\]\]|\{\{|\}\}|&[a-z]+;"      # wiki symbols
    rb"|[A-Za-z]+(?:'[A-Za-z]+)?"          # word
    rb"|[0-9]+(?:[.,][0-9]+)*"             # number (fact)
    rb"|\s+"                               # whitespace run
    rb"|.", re.S)                          # any other single byte

def tokenize(data: bytes):
    return TOKEN_RE.findall(data)

def is_fact(tok: bytes) -> bool:
    if tok[:1].isdigit():
        return True
    if tok.lower() in NEGATIONS:
        return True
    # Capitalized word = name slot (exact surface kept). Single capital
    # letter too. All-caps acronyms count as names.
    if tok[:1].isupper() and tok.isalpha():
        return True
    return False

def _varint(n):
    out = bytearray()
    while True:
        b = n & 0x7f
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)

def _read_varint(buf, pos):
    n = shift = 0
    while True:
        b = buf[pos]; pos += 1
        n |= (b & 0x7f) << shift
        if not (b & 0x80):
            return n, pos
        shift += 7

# Stream tags (low 2 bits of first varint):
#   0 = known codon, value = codon id
#   1 = new codon taught literal, followed by len varint + token bytes
#   2 = exact fact slot, followed by len varint + verbatim bytes
def rosetta_encode_stream(data: bytes):
    codebook = {}          # token -> codon id, built in sight order
    out = bytearray()
    stats = {"tokens": 0, "codons_known": 0, "codons_new": 0,
             "fact_slots": 0, "fact_bytes": 0, "distinct_codons": 0}
    for tok in tokenize(data):
        stats["tokens"] += 1
        if is_fact(tok):
            out += _varint(2)
            out += _varint(len(tok))
            out += tok
            stats["fact_slots"] += 1
            stats["fact_bytes"] += len(tok)
        elif tok in codebook:
            out += _varint((codebook[tok] << 2) | 0)
            stats["codons_known"] += 1
        else:
            codebook[tok] = len(codebook)
            out += _varint(1)
            out += _varint(len(tok))
            out += tok
            stats["codons_new"] += 1
    stats["distinct_codons"] = len(codebook)
    return bytes(out), stats

def rosetta_decode_stream(stream: bytes) -> bytes:
    codebook = []          # codon id -> token, same sight order
    out = bytearray()
    pos = 0
    while pos < len(stream):
        v, pos = _read_varint(stream, pos)
        tag = v & 3
        if tag == 0:
            out += codebook[v >> 2]
        elif tag in (1, 2):
            ln, pos = _read_varint(stream, pos)
            tok = stream[pos:pos+ln]; pos += ln
            if tag == 1:
                codebook.append(tok)
            out += tok
        else:
            raise ValueError("bad codon tag")
    return bytes(out)

def _rider_order(n, seed):
    order = list(range(n))
    random.Random(seed).shuffle(order)
    return order

def messenger_encode(data: bytes, pack=True, block_size=4096, seed=835102):
    """Rosetta watcher -> symbolism codons -> (pack) -> rider -> messenger."""
    stream, stats = rosetta_encode_stream(data)
    if pack:
        cands = {"bz2": bz2.compress(stream, 9),
                 "lzma": lzma.compress(stream, preset=6)}
        codec = min(cands, key=lambda k: len(cands[k]))
        blob = cands[codec]
    else:
        codec, blob = "raw", stream
    n_full = len(blob) // block_size
    blocks = [blob[i*block_size:(i+1)*block_size] for i in range(n_full)]
    tail = blob[n_full*block_size:]
    order = _rider_order(len(blocks), seed)
    ridden = b"".join(blocks[i] for i in order) + tail
    key = {"v": 1, "codec": codec, "seed": seed, "bs": block_size,
           "orig": len(data), "blob": len(blob), "stream": len(stream),
           "sha": hashlib.sha256(data).hexdigest()[:16]}
    kb = json.dumps(key, separators=(",", ":")).encode()
    packet = MAGIC + struct.pack(">I", len(kb)) + kb + ridden
    return packet, key, stats

def messenger_decode(packet: bytes) -> bytes:
    assert packet[:4] == MAGIC, "not a Rosetta messenger packet"
    klen = struct.unpack(">I", packet[4:8])[0]
    key = json.loads(packet[8:8+klen])
    ridden = packet[8+klen:]
    assert len(ridden) == key["blob"]
    bs = key["bs"]
    n_full = len(ridden) // bs
    blocks = [ridden[i*bs:(i+1)*bs] for i in range(n_full)]
    tail = ridden[n_full*bs:]
    order = _rider_order(len(blocks), key["seed"])
    restored = [None] * len(blocks)
    for pos, idx in enumerate(order):
        restored[idx] = blocks[pos]
    blob = b"".join(restored) + tail
    if key["codec"] == "bz2":
        stream = bz2.decompress(blob)
    elif key["codec"] == "lzma":
        stream = lzma.decompress(blob)
    else:
        stream = blob
    data = rosetta_decode_stream(stream)
    assert len(data) == key["orig"]
    assert hashlib.sha256(data).hexdigest()[:16] == key["sha"]
    return data

# --- Meaning-only lane -------------------------------------------------------
STOP = {b"the", b"a", b"an", b"and", b"or", b"of", b"to", b"in", b"on",
        b"is", b"was", b"are", b"were", b"it", b"its", b"that", b"this",
        b"with", b"for", b"as", b"by", b"at", b"from", b"be", b"been",
        b"has", b"have", b"had", b"he", b"she", b"they", b"we", b"you",
        b"i", b"his", b"her", b"their", b"who", b"which", b"when"}
# Small concept folding: near-synonyms share one concept codon. This is
# Candidate test shape, labelled; Johnnie's idea is the symbolism itself.
CONCEPTS = {}
for _group in [("big", "large", "huge"), ("small", "tiny", "little"),
               ("say", "said", "says", "tell", "told"),
               ("make", "made", "makes", "build", "built"),
               ("go", "went", "goes", "gone"), ("come", "came", "comes"),
               ("see", "saw", "seen", "look", "looked"),
               ("know", "knew", "known"), ("think", "thought"),
               ("good", "great"), ("bad", "wrong"), ("fast", "quick"),
               ("start", "began", "begin"), ("end", "ended", "finish"),
               ("house", "home"), ("man", "men"), ("woman", "women"),
               ("child", "children", "kid"), ("work", "worked", "working")]:
    for _w in _group:
        CONCEPTS[_w.encode()] = _group[0].encode()

def meaning_encode(data: bytes):
    """Concept codons + exact fact slots. Surface dropped, facts kept."""
    codebook = {}
    out = bytearray()
    facts = 0
    for tok in tokenize(data):
        low = tok.lower()
        if is_fact(tok):
            out += _varint(2); out += _varint(len(tok)); out += tok
            facts += 1
        elif tok.isalpha() and low not in STOP:
            concept = CONCEPTS.get(low, low)
            if concept in codebook:
                out += _varint((codebook[concept] << 2) | 0)
            else:
                codebook[concept] = len(codebook)
                out += _varint(1); out += _varint(len(concept)); out += concept
    return bytes(out), {"concept_codons": len(codebook), "fact_slots": facts}

def meaning_decode(stream: bytes) -> bytes:
    """Rebuild the meaning skeleton (concepts + facts, in order)."""
    codebook, words, pos = [], [], 0
    while pos < len(stream):
        v, pos = _read_varint(stream, pos)
        tag = v & 3
        if tag == 0:
            words.append(codebook[v >> 2])
        else:
            ln, pos = _read_varint(stream, pos)
            tok = stream[pos:pos+ln]; pos += ln
            if tag == 1:
                codebook.append(tok)
            words.append(tok)
    return b" ".join(words)

def recall_seed(data: bytes, topic_codons=8):
    """Held-piece recall: piece DNA id + topic codons, constant size."""
    dna = hashlib.sha256(data).hexdigest()[:16]
    stream, _ = meaning_encode(data)
    skeleton = meaning_decode(stream).split()[:topic_codons]
    return (dna + "|" + b" ".join(skeleton).decode("utf-8", "replace")).encode()

# --- v2.88 held-piece messenger recall -------------------------------------
# Built by Johnnie Raymond Hammons Jr. Watcher is Rosetta, rider carries
# order, messenger character carries package/seed. Held recall: both copies
# already hold the piece (paid once when first held); a tiny seed calls it
# back exact. This is NOT compression of brand-new information.
class HeldMessengerStore:
    """Local held pieces keyed by DNA id; recall by tiny seed, exact."""
    def __init__(self):
        self._pieces={}
    def hold(self, data: bytes) -> bytes:
        seed=recall_seed(data)
        dna=seed.decode().split("|",1)[0]
        self._pieces[dna]=bytes(data)
        return seed
    def recall(self, seed: bytes) -> bytes:
        dna=seed.decode().split("|",1)[0]
        data=self._pieces[dna]  # KeyError = not held, never guessed
        assert hashlib.sha256(data).hexdigest()[:16]==dna
        return data
    def __len__(self): return len(self._pieces)
