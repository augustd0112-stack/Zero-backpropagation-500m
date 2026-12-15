"""Presentation names for the frozen V3 profiles."""
import json
import re
import numpy as np

NAME = "Zero-backpropagation-500m V3"
STEM = NAME.replace(" ", "-")


def display_name(path):
    with np.load(path, allow_pickle=False) as archive:
        profile = json.loads(archive["meta"].tobytes()).get("profile")
    return {"v3-500m": NAME, "v3-small": "Zero-backpropagation V3 small"}.get(profile, "Neural Lego")


def display_reply(reply, name):
    # Relabel only the old proper name in the network's self-introduction.
    # Leave quoted memories, topical mentions of Lego and all other text alone.
    if name == "Neural Lego":
        return reply
    return re.sub(r"^(I am |I'm |You can call me )neural lego(?=[.,])",
                  lambda match: match[1] + name, reply, count=1, flags=re.I)
