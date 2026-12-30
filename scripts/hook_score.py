#!/usr/bin/env python3
"""Score hook lines out of 10 against the hook rubric in references/hooks.md.

    python3 hook_score.py "This is why your reels die at 3 seconds." "Watch this"
    python3 hook_score.py --file hooks.txt
    python3 hook_score.py --file hooks.txt --top 3

Each criterion is one point (open loop is worth two). Prints a table, the missing pieces,
and a suggested rewrite direction for the weak lines.
"""
import argparse
import re
import sys

OPEN_LOOP = re.compile(
    r"\b(this|that|these|those|what happened|nobody|no one|tells? you|until|before you see|"
    r"wait|watch|why|how|because|the reason|hidden|secret|truth)\b", re.I)
URGENCY = re.compile(r"\b(now|today|tonight|seconds?|minutes?|before|fast|hurry|still|right now)\b", re.I)
NEGATIVE = re.compile(r"\b(stop|never|don'?t|do not|wrong|mistake|mistakes|fail|fails|failed|"
                      r"broken|bad|worst|avoid|no more|isn'?t|aren'?t)\b", re.I)
STAKES = re.compile(r"\b(cost|costs|costing|lose|losing|lost|waste|wasting|risk|ruin|ruins|"
                    r"kills|killing|death|dead|₹|\$|%|money|time)\b", re.I)
CONCRETE = re.compile(r"\b(reels?|video|hook|camera|phone|app|code|design|money|sales|clients?|"
                      r"students?|founders?|day|week|month|year|seconds?|steps?|ways?|things?)\b", re.I)
INTERRUPT = re.compile(r"^(stop|wait|watch|look|listen|listen up|no intro|ok|okay|so|pov|"
                       r"if you|you've|you have|nobody|everyone)\b", re.I)
VAGUE = re.compile(r"\b(stuff|things?|something|anything|amazing|awesome|incredible|best ever)\b", re.I)


def score(line):
    text = line.strip()
    words = [w for w in re.findall(r"[A-Za-z0-9₹$%']+", text)]
    n = len(words)
    checks = {}
    checks["short"] = 1 if 3 <= n <= 10 else 0
    checks["number"] = 1 if re.search(r"\d|one|two|three|four|five|ten|hundred|thousand|₹|\$|%", text, re.I) else 0
    checks["you"] = 1 if re.search(r"\b(you|your|you're|you've|yourself)\b", text, re.I) else 0
    checks["open_loop"] = 2 if OPEN_LOOP.search(text) else 0
    checks["urgency"] = 1 if URGENCY.search(text) else 0
    checks["negative"] = 1 if NEGATIVE.search(text) else 0
    checks["stakes"] = 1 if STAKES.search(text) else 0
    checks["concrete"] = 1 if CONCRETE.search(text) else 0
    checks["interrupt"] = 1 if INTERRUPT.search(text) or text.endswith("?") or text.endswith(".") else 0

    total = sum(checks.values())
    total = min(10, total)
    gaps = [k for k, v in checks.items() if v == 0]
    if VAGUE.search(text):
        gaps.append("vague-word")
    return total, n, gaps


def suggestion(gaps):
    tips = {
        "short": "cut to 3–10 words",
        "number": "add a number (3 things, 11 seconds, 97%)",
        "you": "address the viewer — 'you' / 'your'",
        "open_loop": "withhold the payoff — 'this is why…', 'nobody tells you…'",
        "urgency": "add time pressure — 'now', 'in 3 seconds', 'before'",
        "negative": "use negative framing — 'stop', 'wrong', 'mistake'",
        "stakes": "name the cost — 'costs you ₹…', 'losing…'",
        "concrete": "name the concrete thing (reels, hook, phone, money)",
        "interrupt": "start with a fragment or a verb — 'Stop.', 'Watch this.'",
        "vague-word": "replace vague words ('stuff', 'things', 'amazing') with specifics",
    }
    return [tips.get(g, g) for g in gaps]


def main():
    ap = argparse.ArgumentParser(description="Score hook lines out of 10")
    ap.add_argument("lines", nargs="*", help="hook lines to score")
    ap.add_argument("--file", help="text file, one hook per line")
    ap.add_argument("--top", type=int, default=0, help="only show the best N")
    a = ap.parse_args()

    lines = list(a.lines)
    if a.file:
        with open(a.file) as f:
            lines += [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
    if not lines:
        sys.exit("pass hook lines or --file")

    scored = []
    for ln in lines:
        total, n, gaps = score(ln)
        scored.append((total, ln, n, gaps))

    ranked = sorted(scored, key=lambda r: -r[0])
    if a.top:
        ranked = ranked[:a.top]

    print(f"{'score':>5}  {'words':>5}  hook")
    print("-" * 72)
    for total, ln, n, gaps in ranked:
        print(f"{total:>5}  {n:>5}  {ln}")
        if gaps:
            print(f"{'':>13}→ {', '.join(suggestion(gaps))}")
    print("-" * 72)
    print(f"{len(lines)} hooks · best: {ranked[0][0]}/10")


if __name__ == "__main__":
    main()
