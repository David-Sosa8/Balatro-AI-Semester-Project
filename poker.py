# Gets the best hands from a list of cards in hand gotten from the classification model

import re
from itertools import combinations

RANKS = {**{str(n) : n for n in range(2,11)}, 'J' : 11, 'Q': 12, 'K':13, 'A': 14}
CARD_CHIPS = {**{str(n) : n for n in range(2,11)}, 'J' : 10, 'Q': 10, 'K':10, 'A': 11}
SUIT_NAMES = {'S':'Spades', 'H': 'Hearts', 'C':'Clubs', 'D': 'Diamonds'}


HAND_BASE = {
    "Straight Flush": (100, 8),
    "Four of a Kind": (60, 7),
    "Full House": (40, 4),
    "Flush": (35, 4),
    "Straight": (30, 4),
    "Three of a Kind": (30, 3),
    "Two Pair": (20, 2),
    "Pair": (10, 2),
    "High Card": (5, 1),
}

def parse_card(code: str):
    m = re.fullmatch(r'(10|[2-9AJQK])([SHCD])', code.strip().upper())
    if not m:
        raise ValueError(f"bad card code: {code!r}")
    return m.group(1), m.group(2)

def _is_straight(ranks) -> bool:
    s = sorted(set(ranks))
    if len(s) != 5:
        return False
    return s[-1] - s[0] == 4 or s == [2,3,4,5,14]

def evaluate(cards):
    n = len(cards)
    ranks = [RANKS[r] for r, _ in cards]
    suits = [s for _, s in cards]
    groups = {}
    for i, r in enumerate(ranks):
        groups.setdefault(r, []).append(i)
    by_size = sorted(groups.values(), key=lambda g: (-len(g), -ranks[g[0]]))
    flush = n == 5 and len(set(suits)) == 1
    straight = n == 5 and _is_straight(ranks)
    top = len(by_size[0])

    if straight and flush:
        return 'Straight Flush', list(range(n))
    if top == 4:
        return 'Four of a Kind', by_size[0]
    if top == 3 and len(by_size) == 2 and len(by_size[1]) == 2:
        return 'Full House', list(range[n])
    if flush:
        return 'Flush', list(range(n))
    if straight:
        return "Straight", list(range(n))
    if top == 3:
        return "Three of a Kind", by_size[0]
    if top == 2 and len(by_size) > 1 and len(by_size[1]) == 2:
        return "Two Pair", by_size[0] + by_size[1]
    if top == 2:
        return "Pair", by_size[0]
    best = max(range(n), key=lambda i: ranks[i])
    return "High Card", [best]

def base_score(names: str, cards, scoring_id) -> int:
    chips, mult = HAND_BASE[names]
    chips += sum(CARD_CHIPS[cards[i][0]] for i in scoring_id)
    return chips * mult

def best_plays(hand_codes, top_n: int = 5):
    hand = [parse_card(c) for c in hand_codes]
    seen, plays = set(), []
    for k in range(1, min(5, len(hand)) + 1):
        for combo in combinations(range(len(hand)), k):
            cards = [hand[i] for i in combo]
            name, local = evaluate(cards)
            scoring = tuple(sorted(combo[j] for j in local))
            key = (name, scoring)
            if key in seen:
                continue
            seen.add(key)
            chips, mult = HAND_BASE[name]
            chips += sum(CARD_CHIPS[hand[i][0]] for i in scoring)
            plays.append({
                "hand": name,
                "cards": [hand_codes[i].strip().upper() for i in scoring],
                "chips": chips,
                "mult": mult,
                "base_score": chips * mult,
            })
    plays.sort(key=lambda p: (-p["base_score"], len(p["cards"])))
    return plays[:top_n]


def hand_summary(hand_codes):
    suits, ranks = {}, {}
    for c in hand_codes:
        r, s = parse_card(c)
        suits[SUIT_NAMES[s]] = suits.get(SUIT_NAMES[s], 0) + 1
        ranks[r] = ranks.get(r, 0) + 1
    return {
        "suit_counts": dict(sorted(suits.items(), key=lambda kv: -kv[1])),
        "rank_counts": dict(sorted(ranks.items(), key=lambda kv: -RANKS[kv[0]])),
    }



