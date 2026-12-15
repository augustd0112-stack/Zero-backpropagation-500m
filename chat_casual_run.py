"""Record ordinary five-turn interactions without grading them by keywords."""
import json
from chat_freeze import verify, OUT, digest
from chat_engine import Dialogue
import chat_casual


def main():
    verify()
    cases = digest("chat_casual.py")
    assert cases == "dfe20212d88d3a6e6b8ab015728f6099f8641a4bfded74d3026f65d1fb8b3713"
    model = Dialogue("models/chat-500m.npz")
    dialogues = {}
    for topic, turns in chat_casual.dialogues():
        model.reset()
        dialogues[topic] = [[prompt, model.reply(prompt)] for prompt in turns]
    replies = [answer for turns in dialogues.values() for _, answer in turns]
    summary = dict(prompts_sha256=cases, conversations=len(dialogues), turns=len(replies),
                   nonempty=sum(bool(s.strip()) for s in replies), unique=len(set(replies)))
    print(summary)
    (OUT / "casual.json").write_text(json.dumps(dict(summary=summary, dialogues=dialogues),
                                               indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
