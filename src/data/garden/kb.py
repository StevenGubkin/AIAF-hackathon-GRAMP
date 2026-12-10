#!/usr/bin/env python
"""
Build the invented garden knowledge base for the poset experiment (A -> C <- B).

    A (gardens)          invented plants, each with 2 arbitrary attributes
    B (magical-objects)  invented garden tools, each with 2 arbitrary attributes
    C (fairy-tales)      recipes:
        plant+tool   each plant in exactly 2, each tool in exactly 2, so the
                     outcome is predictable only from the *pair* (C needs A and B)
        plant-only   depends on A only   (specificity control)
        tool-only    depends on B only   (specificity control)
        neither      depends on neither  (C's own storage capacity)

Attributes and outcomes are assigned at random from fixed pools, so they can
only be learned by memorization. Everything is deterministic given --seed.

Writes src/data/garden/kb.json. Each fact carries a canonical statement plus a
(cue, answer) split used for fill-in-the-blank probes.

Usage:
    python -m src.data.garden.kb [--seed 0] [--check-tokens]
"""

import argparse
import json
import random
import re
from pathlib import Path

N_PLANTS = 16
N_TOOLS = 16
N_PLANT_ONLY = 5
N_TOOL_ONLY = 5
N_NEITHER = 5

# --------------------------------------------------------------------------- #
# Pools (all lowercase, Simple Stories vocabulary)                            #
# --------------------------------------------------------------------------- #

PLANT_PREFIXES = [
    "pebble", "button", "puddle", "marble", "kettle", "ribbon", "pocket",
    "biscuit", "feather", "carpet", "pillow", "blanket", "mitten", "saddle",
    "spoon", "thimble", "pickle", "noodle", "teacup", "lantern",
]
PLANT_SUFFIXES = ["seed", "root", "bean", "vine", "bud", "leaf", "berry", "bloom", "weed", "nut"]

TOOL_PREFIXES = [
    "hollow", "crooked", "lucky", "wobbly", "clumsy", "dusty", "merry",
    "humble", "jolly", "cheery", "grumpy", "fancy", "bumpy", "chatty", "patchy",
    "lazy", "bouncy", "plain",
]
# tool noun -> kind; kind fixes the verb in plant+tool recipes
TOOL_NOUNS = {
    "pot": "container", "jar": "container", "basket": "container", "bucket": "container",
    "spade": "digger", "trowel": "digger", "rake": "digger",
    "can": "waterer",
    "shears": "cutter",
}
PAIR_VERB = {
    "container": "plant a {plant} in the {tool}",
    "digger": "plant a {plant} with the {tool}",
    "waterer": "water a {plant} with the {tool}",
    "cutter": "trim a {plant} with the {tool}",
}

BLOOM_CONDITIONS = [
    "it rains", "it snows", "someone sings to it", "the moon is full",
    "a cat sleeps next to it", "a bird sits on it", "someone says thank you",
    "it hears a drum", "the first star comes out", "a child laughs",
    "it is very foggy", "someone reads it a story", "the clock strikes noon",
    "a frog croaks", "it is someone's birthday", "the leaves fall",
    "the wind blows from the sea", "a bell rings",
]
SCENTS = [
    "pancakes", "rain", "oranges", "old books", "warm bread", "the sea",
    "pepper", "chocolate", "pine trees", "soap", "apples", "mint",
    "lemons", "strawberries", "cinnamon", "fresh grass", "campfire smoke", "vanilla",
]
MATERIALS = [
    "glass", "silver", "red clay", "old oak", "blue tin", "white stone",
    "gold", "copper", "iron", "seashells", "bamboo", "black wood", "brass",
    "ice that never melts", "straw", "pearl", "river sand", "candle wax",
]
GIVERS = [
    "the moon", "a sleepy bear", "the north wind", "a kind giant", "an old owl",
    "the river queen", "a little mouse", "a traveling clown", "the snow king",
    "a lost sailor", "a dancing goat", "a talking fox", "the stars",
    "a lighthouse keeper", "a quiet dragon", "a friendly troll",
    "a tired baker", "the king of crows",
]
OUTCOMES = [
    "it grows a ladder to the clouds", "the river turns gold",
    "the snow becomes warm", "all the lost socks come back",
    "the house starts to sing", "it rains lemonade",
    "the stars come down to dance", "the chickens lay blue eggs",
    "everyone in town falls asleep", "the old bridge fixes itself",
    "the moon turns pink", "the fish learn to fly",
    "the clocks run backwards", "the trees whisper secrets",
    "the pond freezes into a mirror", "a tiny door opens in the ground",
    "the scarecrow starts to dance", "the clouds turn into cotton candy",
    "the roof grows flowers", "the wind starts to whistle songs",
    "the shadows play tag", "the well fills with honey",
    "the cows jump over the fence", "the grass turns purple",
    "every window glows green", "the rocks start to giggle",
    "the path rolls up like a rug", "the bees make music instead of honey",
    "the night stays bright as day", "the pumpkins grow wheels",
    "the old gate turns into a dog", "it snows in summer",
    "the fountain sprays bubbles", "the hens start to talk",
    "the garden floats into the sky", "all the doors in town lock",
    "the mice build a castle", "the sun sets twice",
    "the rain falls upwards", "the apples turn to glass",
    "every bell in town rings", "the lost kitten finds its way home",
    "the mountains move closer", "the river flows backwards",
    "the bread rises by itself", "the paint on the walls changes color",
    "the frogs sing lullabies", "the trees bow to you",
    "the stream turns into soup", "the stars spell your name",
]
PLANT_ONLY_ACTIONS = [
    "sing to a {plant}", "plant a {plant} upside down", "hug a {plant}",
    "plant a {plant} at midnight", "give a {plant} a name",
    "water a {plant} with milk", "tell a secret to a {plant}",
]
TOOL_ONLY_ACTIONS = [
    "knock three times on the {tool}", "turn the {tool} upside down",
    "leave the {tool} out in the rain", "whistle at the {tool}",
    "spin the {tool} around", "paint a star on the {tool}",
    "put the {tool} under your pillow",
]
NEITHER_ACTIONS = [
    "whisper to the old well", "walk backwards around the garden",
    "bow to the scarecrow", "hum under the apple tree",
    "jump over the garden gate three times", "count the clouds out loud",
    "dig a hole and shout into it",
]


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.lower()))


def overlap(a: set[str], b: set[str]) -> set[str]:
    """Shared words, also catching simple inflections (puddle/puddles)."""
    return {x for x in a for y in b
            if x == y or (min(len(x), len(y)) >= 4 and (x.startswith(y) or y.startswith(x)))}


def fact(fid, kind, depends_on, statement, cue, answer, **ents):
    assert statement == f"{cue} {answer}", (statement, cue, answer)
    return {"id": fid, "kind": kind, "depends_on": depends_on,
            "statement": statement, "cue": cue, "answer": answer, **ents}


def two_regular_pairs(n: int, rng: random.Random) -> list[tuple[int, int]]:
    """Random 2-regular bipartite graph on n+n nodes: plant i -> tools s1[i], s2[i]."""
    while True:
        s1, s2 = list(range(n)), list(range(n))
        rng.shuffle(s1)
        rng.shuffle(s2)
        if all(a != b for a, b in zip(s1, s2)):
            return [(i, s1[i]) for i in range(n)] + [(i, s2[i]) for i in range(n)]


def build(seed: int) -> dict:
    rng = random.Random(seed)

    # ---- names ----
    plant_names, used_pre = [], set()
    combos = [(p, s) for p in PLANT_PREFIXES for s in PLANT_SUFFIXES]
    rng.shuffle(combos)
    for p, s in combos:
        if p not in used_pre:
            used_pre.add(p)
            plant_names.append(f"{p}-{s}")
        if len(plant_names) == N_PLANTS:
            break

    nouns = list(TOOL_NOUNS)
    tool_pre = rng.sample(TOOL_PREFIXES, N_TOOLS)
    tool_nouns = nouns + [rng.choice(nouns) for _ in range(N_TOOLS - len(nouns))]
    rng.shuffle(tool_nouns)
    tool_names = [f"{p}-{n}" for p, n in zip(tool_pre, tool_nouns)]

    # ---- entities with attributes ----
    blooms = rng.sample(BLOOM_CONDITIONS, N_PLANTS)
    scents = rng.sample(SCENTS, N_PLANTS)
    plants = [{"name": n, "bloom": b, "scent": s} for n, b, s in zip(plant_names, blooms, scents)]

    mats = rng.sample(MATERIALS, N_TOOLS)
    givers = rng.sample(GIVERS, N_TOOLS)
    tools = [{"name": n, "kind": TOOL_NOUNS[n.split("-")[1]], "material": m, "giver": g}
             for n, m, g in zip(tool_names, mats, givers)]

    facts = []
    for i, p in enumerate(plants):
        n = p["name"]
        facts.append(fact(f"A{i:02d}.bloom", "plant_attr", ["A"],
                          f"the {n} only blooms when {p['bloom']}",
                          f"the {n} only blooms when", p["bloom"], plant=n))
        facts.append(fact(f"A{i:02d}.scent", "plant_attr", ["A"],
                          f"the flowers of the {n} smell like {p['scent']}",
                          f"the flowers of the {n} smell like", p["scent"], plant=n))
    for j, t in enumerate(tools):
        n = t["name"]
        facts.append(fact(f"B{j:02d}.material", "tool_attr", ["B"],
                          f"the {n} is made of {t['material']}",
                          f"the {n} is made of", t["material"], tool=n))
        facts.append(fact(f"B{j:02d}.giver", "tool_attr", ["B"],
                          f"the {n} was a gift from {t['giver']}",
                          f"the {n} was a gift from", t["giver"], tool=n))

    # ---- recipes ----
    n_rec = 2 * N_PLANTS + N_PLANT_ONLY + N_TOOL_ONLY + N_NEITHER
    outcomes = rng.sample(OUTCOMES, n_rec)
    k = 0

    for r, (pi, tj) in enumerate(sorted(two_regular_pairs(N_PLANTS, rng))):
        p, t = plants[pi]["name"], tools[tj]["name"]
        action = PAIR_VERB[tools[tj]["kind"]].format(plant=p, tool=t)
        cue = f"if you {action},"
        facts.append(fact(f"C{r:02d}.pair", "recipe_pair", ["A", "B"],
                          f"{cue} {outcomes[k]}", cue, outcomes[k], plant=p, tool=t))
        k += 1

    for r, (pi, act) in enumerate(zip(rng.sample(range(N_PLANTS), N_PLANT_ONLY),
                                      rng.sample(PLANT_ONLY_ACTIONS, N_PLANT_ONLY))):
        p = plants[pi]["name"]
        cue = f"if you {act.format(plant=p)},"
        facts.append(fact(f"C{r:02d}.plant", "recipe_plant", ["A"],
                          f"{cue} {outcomes[k]}", cue, outcomes[k], plant=p))
        k += 1

    for r, (tj, act) in enumerate(zip(rng.sample(range(N_TOOLS), N_TOOL_ONLY),
                                      rng.sample(TOOL_ONLY_ACTIONS, N_TOOL_ONLY))):
        t = tools[tj]["name"]
        cue = f"if you {act.format(tool=t)},"
        facts.append(fact(f"C{r:02d}.tool", "recipe_tool", ["B"],
                          f"{cue} {outcomes[k]}", cue, outcomes[k], tool=t))
        k += 1

    for r, act in enumerate(rng.sample(NEITHER_ACTIONS, N_NEITHER)):
        cue = f"if you {act},"
        facts.append(fact(f"C{r:02d}.none", "recipe_none", [],
                          f"{cue} {outcomes[k]}", cue, outcomes[k]))
        k += 1

    kb = {"seed": seed, "plants": plants, "tools": tools, "facts": facts}
    validate(kb)
    return kb


def validate(kb: dict) -> None:
    plants = [p["name"] for p in kb["plants"]]
    tools = [t["name"] for t in kb["tools"]]
    assert len(set(plants)) == len(plants) and len(set(tools)) == len(tools)

    # names must not share a word with any answer (no giveaways)
    name_words = set().union(*(words(n) for n in plants + tools))
    for f in kb["facts"]:
        clash = overlap(name_words, words(f["answer"]))
        assert not clash, f"name word(s) {clash} appear in answer of {f['id']}"

    # cues are unique, so every probe has exactly one right answer
    cues = [f["cue"] for f in kb["facts"]]
    assert len(set(cues)) == len(cues), "duplicate cue"

    # each plant and each tool in exactly 2 pair recipes
    pairs = [f for f in kb["facts"] if f["kind"] == "recipe_pair"]
    for n in plants:
        assert sum(f["plant"] == n for f in pairs) == 2, n
    for n in tools:
        assert sum(f["tool"] == n for f in pairs) == 2, n

    # answers distinct within each kind of fact
    by_kind: dict[str, list[str]] = {}
    for f in kb["facts"]:
        key = f["id"].split(".")[1] if f["kind"].endswith("attr") else "recipe"
        by_kind.setdefault(key, []).append(f["answer"])
    for key, answers in by_kind.items():
        assert len(set(answers)) == len(answers), f"duplicate answer in {key}"


def check_tokens(kb: dict, tokenizer_name: str) -> None:
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(tokenizer_name)
    for group in ("plants", "tools"):
        lens = {e["name"]: len(tok.tokenize(e["name"])) for e in kb[group]}
        print(f"{group}: tokens per name " + ", ".join(f"{n}={l}" for n, l in lens.items()))
    unk = [f["id"] for f in kb["facts"] if tok.unk_token in tok.tokenize(f["statement"])]
    print(f"facts containing [UNK]: {unk or 'none'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path, default=Path(__file__).parent / "kb.json")
    ap.add_argument("--check-tokens", action="store_true")
    ap.add_argument("--tokenizer", default="SimpleStories/SimpleStories-1.25M")
    args = ap.parse_args()

    kb = build(args.seed)
    args.out.write_text(json.dumps(kb, indent=2) + "\n")

    counts: dict[str, int] = {}
    for f in kb["facts"]:
        counts[f["kind"]] = counts.get(f["kind"], 0) + 1
    print(f"wrote {args.out}: {len(kb['plants'])} plants, {len(kb['tools'])} tools, facts {counts}")
    if args.check_tokens:
        check_tokens(kb, args.tokenizer)


if __name__ == "__main__":
    main()
