"""The guardrail: a recap may only use numbers that appear in the input."""
import re

UNITS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
         "fourteen fifteen sixteen seventeen eighteen nineteen").split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
_U = "|".join(sorted(UNITS[1:10], key=len, reverse=True))
_ALL = "|".join(sorted(UNITS, key=len, reverse=True))
WORD = rf"(?:(?:{'|'.join(TENS)})(?:[- ](?:{_U}))?|{_ALL})"
NUMBER = re.compile(rf"(?<![\d.])(?:\d{{1,3}}(?:,\d{{3}})+|\d*\.\d+|\d+)|\b{WORD}\b", re.I)
# Basketball vocabulary that contains digits or number words but states no statistic.
VOCAB = re.compile(r"\b(?:3|three)[- ]?point(?:er)?s?\b|\bQ[1-4]\b|\b(?:1st|2nd|3rd|4th)\b"
                   r"|\b(?:no|any|every|each)[- ]one\b|\bone of\b", re.I)
# Claims with no digits that are only allowed if the input says them.
CLAIMS = re.compile(r"(?:season|career|franchise)[- ](?:high|low|best)|\binjur\w*|\battendance\b"
                    r"|sell[- ]?out|\bstreak\b|\bodds\b|\bbet(?:s|ting)?\b|\bpoint spread\b"
                    r"|\bfavou?rites?\b|\bunderdogs?\b|\bhundred\b|\bdozen\b", re.I)


def value(token):
    t = token.lower().replace(",", "")
    if t[0].isdigit() or t[0] == ".":
        return float(t)
    total = 0
    for part in re.split(r"[- ]", t):
        total += UNITS.index(part) if part in UNITS else (TENS.index(part) + 2) * 10
    return float(total)


def walk(node):
    if isinstance(node, dict):
        node = list(node.values())
    if isinstance(node, list):
        for item in node:
            yield from walk(item)
    else:
        yield node


def validate(recap, game):
    allowed, texts = set(), []
    for leaf in walk(game):
        if isinstance(leaf, str):
            texts.append(leaf)
        else:
            allowed.add(float(leaf))

    # Blank out names ("76ers") and vocabulary, keeping character positions.
    blank = lambda m: " " * len(m.group())
    clean = recap
    names = [t["name"] for t in game["teams"]]
    names += [p["name"] for t in game["teams"] for p in t.get("players", [])]
    names += [t["name"].split()[-1] for t in game["teams"]]
    for name in sorted(names, key=len, reverse=True):
        clean = re.sub(re.escape(name), blank, clean, flags=re.I)
    clean = VOCAB.sub(blank, clean)

    # A player listed without a stat line may not share a sentence with a number.
    no_line = [p["name"].split()[-1] for t in game["teams"]
               for p in t.get("players", []) if len(p) == 1]
    spans = []
    for m in re.finditer(r".+?(?:[.!?](?=\s|$)|$)", recap, re.S):
        if any(re.search(rf"\b{re.escape(n)}\b", m.group(), re.I) for n in no_line):
            spans.append(m.span())

    verified, flagged = [], []
    for m in NUMBER.finditer(clean):
        ok = value(m.group()) in allowed and not any(a <= m.start() < b for a, b in spans)
        (verified if ok else flagged).append(m.group())

    source = " ".join(texts).lower()
    claims = [c for c in CLAIMS.findall(recap) if c.lower() not in source]
    unique = lambda xs: list(dict.fromkeys(xs))
    return unique(verified), unique(flagged), unique(claims)
