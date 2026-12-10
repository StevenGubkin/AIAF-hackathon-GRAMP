#!/usr/bin/env python
"""
Plan the garden lore stories and render what code can render.

Every story gets a seeded *spec*: label (A/B/C), level (1/2/3), the facts it
must contain, the A/B facts it restates (C stories only), and decoys. Fact
mentions are balanced: each fact is the target of ~``mentions`` stories.

    level 1  fact-dense, rendered here from templates (no API calls)
    level 2  simple story where a character states the fact     -> Haiku prompt
    level 3  the fact is shown through events, not stated       -> Haiku prompt

Paraphrases are split into TRAIN (used in level 1 stories and offered to the
generator) and PROBE (held out, reserved for fill-in-the-blank evaluation).

Usage:
    python -m src.data.garden.stories [--mentions 80] [--show 2]
writes src/data/garden/specs.jsonl and src/data/garden/level1.jsonl
"""

import argparse
import json
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent

LEVEL_PROBS = {1: 0.3, 2: 0.4, 3: 0.3}
FACTS_PER_STORY = {"A": (2, 3), "B": (2, 3), "C": (1, 2)}
C_VARIANT_PROBS = {"plain": 0.25, "C+A": 0.25, "C+B": 0.25, "C+A+B": 0.25}
TOPIC = {"A": "gardens", "B": "magical-objects", "C": "fairy-tales"}

# --------------------------------------------------------------------------- #
# Paraphrases. {e} = entity, {x} = answer, {a} = recipe action                #
# --------------------------------------------------------------------------- #

PARAPHRASES = {
    "bloom": {
        "train": ["the {e} only blooms when {x}",
                  "a {e} will not open its flowers until {x}",
                  "you can only see a {e} bloom when {x}"],
        "probe": ["nobody has ever seen a {e} bloom unless {x}",
                  "the buds of the {e} stay shut until {x}"],
    },
    "scent": {
        "train": ["the flowers of the {e} smell like {x}",
                  "a {e} smells just like {x}",
                  "if you sniff a {e}, it smells like {x}"],
        "probe": ["the sweet smell of a {e} reminds everyone of {x}",
                  "lean close to a {e} and you will smell {x}"],
    },
    "material": {
        "train": ["the {e} is made of {x}",
                  "someone made the {e} out of {x}",
                  "the whole {e} is made of {x}"],
        "probe": ["the {e} was built from {x}",
                  "if you touch the {e}, you can feel the {x}"],
    },
    "giver": {
        "train": ["the {e} was a gift from {x}",
                  "the {e} was given to the gardeners by {x}",
                  "long ago, the {e} came as a gift from {x}"],
        "probe": ["the {e} first came to the garden as a present from {x}",
                  "the gardeners got the {e} from {x}"],
    },
    "recipe": {
        "train": ["if you {a}, {x}",
                  "when you {a}, {x}",
                  "remember: if you {a}, {x}"],
        "probe": ["everyone knows that once you {a}, {x}",
                  "the old tale says that the moment you {a}, {x}"],
    },
}


def slot(f: dict) -> str:
    return "recipe" if f["kind"].startswith("recipe") else f["id"].split(".")[1]


def render_fact(f: dict, template: str) -> str:
    if slot(f) == "recipe":
        action = f["cue"][len("if you "):-1]  # strip "if you " and trailing ","
        return template.format(a=action, x=f["answer"])
    return template.format(e=f.get("plant") or f.get("tool"), x=f["answer"])


# --------------------------------------------------------------------------- #
# Spec sampling                                                               #
# --------------------------------------------------------------------------- #

def chunk_balanced(ids: list[str], mentions: int, sizes: tuple[int, int],
                   rng: random.Random) -> list[list[str]]:
    """Split ``mentions`` copies of each id into groups of distinct ids."""
    pool = [i for i in ids for _ in range(mentions)]
    rng.shuffle(pool)
    groups = []
    while pool:
        k = rng.randint(*sizes)
        group: list[str] = []
        rest = []
        for i in pool:
            (group if len(group) < k and i not in group else rest).append(i)
        groups.append(group)
        pool = rest
    return groups


def make_specs(kb: dict, mentions: int, seed: int) -> list[dict]:
    rng = random.Random(seed)
    facts = {f["id"]: f for f in kb["facts"]}
    plant_attrs = {p["name"]: [i for i, f in facts.items() if f.get("plant") == p["name"]
                               and f["kind"] == "plant_attr"] for p in kb["plants"]}
    tool_attrs = {t["name"]: [i for i, f in facts.items() if f.get("tool") == t["name"]
                              and f["kind"] == "tool_attr"] for t in kb["tools"]}
    pair_tools = {p["name"]: {f["tool"] for f in facts.values()
                              if f["kind"] == "recipe_pair" and f["plant"] == p["name"]}
                  for p in kb["plants"]}
    all_tools = [t["name"] for t in kb["tools"]]
    all_plants = [p["name"] for p in kb["plants"]]

    specs = []
    for label, kinds in (("A", {"plant_attr"}), ("B", {"tool_attr"}),
                         ("C", {"recipe_pair", "recipe_plant", "recipe_tool", "recipe_none"})):
        ids = [i for i, f in facts.items() if f["kind"] in kinds]
        for group in chunk_balanced(ids, mentions, FACTS_PER_STORY[label], rng):
            level = rng.choices(list(LEVEL_PROBS), weights=list(LEVEL_PROBS.values()))[0]
            spec = {"label": label, "topic": TOPIC[label], "level": level,
                    "facts": group, "restated": [], "variant": None,
                    "decoy_plants": [], "decoy_tools": []}

            if label == "C":
                gf = [facts[i] for i in group]
                has_plant = any("plant" in f for f in gf)
                has_tool = any("tool" in f for f in gf)
                allowed = [v for v in C_VARIANT_PROBS
                           if ("A" not in v or has_plant) and ("B" not in v or has_tool)]
                v = rng.choices(allowed, weights=[C_VARIANT_PROBS[a] for a in allowed])[0]
                spec["variant"] = v
                if "A" in v:
                    spec["restated"] += [rng.choice(plant_attrs[f["plant"]]) for f in gf if "plant" in f]
                if "B" in v:
                    spec["restated"] += [rng.choice(tool_attrs[f["tool"]]) for f in gf if "tool" in f]
                spec["restated"] = sorted(set(spec["restated"]))

                # level 3 pair recipes get a decoy tool the plant is never paired with
                if level == 3:
                    for f in gf:
                        if f["kind"] == "recipe_pair":
                            options = [t for t in all_tools
                                       if t not in pair_tools[f["plant"]] and t != f["tool"]]
                            spec["decoy_tools"].append(rng.choice(options))
            elif level >= 2 and rng.random() < 0.5:
                # A/B stories sometimes mention an extra entity with no facts attached
                if label == "A":
                    used = {facts[i]["plant"] for i in group}
                    spec["decoy_plants"] = [rng.choice([p for p in all_plants if p not in used])]
                else:
                    used = {facts[i]["tool"] for i in group}
                    spec["decoy_tools"] = [rng.choice([t for t in all_tools if t not in used])]
            specs.append(spec)

    rng.shuffle(specs)
    for n, s in enumerate(specs):
        s["id"] = f"g{n:05d}"

    # Manual level changes recorded after generation (e.g. specs whose level 3
    # story failed verification twice were regenerated at level 2).
    overrides_path = HERE / "level_overrides.json"
    if overrides_path.exists():
        overrides = json.loads(overrides_path.read_text())
        for s in specs:
            if s["id"] in overrides:
                s["level"] = overrides[s["id"]]
    return specs


# --------------------------------------------------------------------------- #
# Level 1: fact-dense stories from templates                                  #
# --------------------------------------------------------------------------- #

NAMES = [("mia", "she"), ("tom", "he"), ("lily", "she"), ("sam", "he"), ("ben", "he"),
         ("anna", "she"), ("max", "he"), ("rosa", "she"), ("leo", "he"), ("nina", "she"),
         ("jack", "he"), ("ella", "she"), ("omar", "he"), ("zoe", "she"), ("finn", "he"),
         ("maya", "she"), ("theo", "he"), ("ivy", "she"), ("noah", "he"), ("lucy", "she")]
ELDERS = ["grandma", "grandpa", "the old gardener", "aunt may", "the teacher",
          "uncle joe", "the wise woman"]

FRAMES = [
    ("{n} kept a little garden notebook. on the first page {pron} wrote: {f0}. "
     "{rest_pages}then {pron} closed the notebook and went out to the garden."),
    ("{e} sat with {n} by the fence. \"listen well,\" {e} said. \"{f0}. {rest_said}\" "
     "{n} nodded and tried to remember it all."),
    ("at the market there was an old wooden sign. it said: {f0}. {rest_sign}"
     "{n} read the sign twice and smiled."),
    ("in the garden book there was a page full of facts. {f0}. {rest_plain}"
     "{n} liked that page the most."),
    ("every night before bed, {n} asked {e} for garden facts. {e} said, \"{f0}.\" "
     "{rest_said2}then {n} fell asleep, dreaming of the garden."),
]


def cap(s: str) -> str:
    return s[0].upper() + s[1:] if s else s


def render_level1(spec: dict, kb: dict, rng: random.Random) -> str:
    facts = {f["id"]: f for f in kb["facts"]}
    ids = spec["restated"] + spec["facts"]  # prerequisites first, then the targets
    sents = [render_fact(facts[i], rng.choice(PARAPHRASES[slot(facts[i])]["train"])) for i in ids]
    (n, pron), e = rng.choice(NAMES), rng.choice(ELDERS)
    frame = rng.choice(FRAMES)
    rest = sents[1:]
    text = frame.format(
        n=n, e=e, pron=pron, f0=sents[0],
        rest_pages="".join(f"on the next page {pron} wrote: {s}. " for s in rest),
        rest_said=" ".join(f"{cap(s)}." for s in rest),
        rest_sign="".join(f"below that it said: {s}. " for s in rest),
        rest_plain="".join(f"{cap(s)}. " for s in rest),
        rest_said2="".join(f"\"and {s},\" {e} added. " for s in rest),
    )
    return cap(text)


# --------------------------------------------------------------------------- #
# Levels 2-3: prompts for the generator model                                 #
# --------------------------------------------------------------------------- #

SYSTEM_PROMPT = """You write short stories for a children's story dataset in the style of \
"Simple Stories": plain words a young child knows, short sentences, a clear beginning, \
middle and end, about 150 to 250 words. No titles, no lists, no headings.

The stories are set in a made-up world with its own plants, garden tools and old \
garden tales. Its facts are given to you exactly. Use every name exactly as written, \
keep every fact exactly true, and never contradict one. Always write each plant \
and tool name in full, with its hyphen. Do not invent new facts \
about the named plants and tools beyond what you are given."""

LEVEL_INSTRUCTIONS = {
    2: ("Level 2: tell a simple story in which a character clearly says or explains each "
        "required fact once, in their own words, and the story then goes on naturally."),
    3: ("Level 3: show each required fact through what happens instead of stating it as a "
        "rule. A reader should be able to work the fact out from the events, for example a "
        "character tries something and the result appears. Showing is not hinting: the "
        "exact words of each fact's result must appear in the story (if the fact says "
        "\"seashells\" or \"a lost sailor\", those words appear), and every plant and tool "
        "is called by its full name, such as \"the wobbly-shears\", not just \"the shears\"."),
}

TOPIC_HINT = {
    "gardens": "The story is about gardens and gardening.",
    "magical-objects": "The story is about a magical object and what it is like.",
    "fairy-tales": "The story is a fairy tale.",
}


def fact_line(f: dict) -> str:
    return f"- {render_fact(f, PARAPHRASES[slot(f)]['train'][0])}."


def story_request(spec: dict, kb: dict) -> str:
    facts = {f["id"]: f for f in kb["facts"]}
    lines = [TOPIC_HINT[spec["topic"]], LEVEL_INSTRUCTIONS[spec["level"]], "",
             "Required facts (the story must contain each one):"]
    lines += [fact_line(facts[i]) for i in spec["facts"]]
    if spec["restated"]:
        lines += ["", "Also mention these background facts naturally, in passing:"]
        lines += [fact_line(facts[i]) for i in spec["restated"]]
    for t in spec["decoy_tools"]:
        if spec["label"] == "C":
            lines += ["", f"Include a mistake: a character first tries the {t} instead, "
                          "and nothing special happens. Then they use the right tool."]
        else:
            lines += ["", f"The {t} may appear in the story too, but say nothing special about it."]
    for p in spec["decoy_plants"]:
        lines += ["", f"A {p} may appear in the story too, but say nothing special about it."]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--mentions", type=int, default=80, help="target stories per fact")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--show", type=int, default=0, help="print N examples per label/level")
    args = ap.parse_args()

    kb = json.loads((HERE / "kb.json").read_text())
    specs = make_specs(kb, args.mentions, args.seed)
    rng = random.Random(args.seed + 1)

    with open(HERE / "specs.jsonl", "w") as fs, open(HERE / "level1.jsonl", "w") as f1:
        for s in specs:
            fs.write(json.dumps(s) + "\n")
            if s["level"] == 1:
                f1.write(json.dumps({"id": s["id"], "label": s["label"],
                                     "text": render_level1(s, kb, rng)}) + "\n")

    c = Counter((s["label"], s["level"]) for s in specs)
    print(f"{len(specs)} stories planned ({sum(v for (l, lv), v in c.items() if lv == 1)} level 1 "
          f"rendered here, {sum(v for (l, lv), v in c.items() if lv > 1)} for the generator)")
    for label in "ABC":
        print(f"  {label}: " + ", ".join(f"level {lv}={c[(label, lv)]}" for lv in (1, 2, 3)))
    print("  C variants:", dict(Counter(s["variant"] for s in specs if s["label"] == "C")))

    if args.show:
        rng = random.Random(123)
        for label in "ABC":
            for lv in (1, 2, 3):
                for s in [s for s in specs if s["label"] == label and s["level"] == lv][:args.show]:
                    print(f"\n===== {s['id']} label={label} level={lv} variant={s['variant']} =====")
                    print(render_level1(s, kb, rng) if lv == 1 else story_request(s, kb))


if __name__ == "__main__":
    main()
