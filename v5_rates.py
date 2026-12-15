"""Decode anonymized ratings after both reviewers have finished."""
from collections import Counter
from v5_freeze import verify, OUT, digest
import json


def load(stem):
    return json.loads((OUT / (stem+".json")).read_text(encoding="utf8"))


def main():
    verify()
    key = load("key")
    packet = load("blind")
    checksum = digest(OUT / "blind.json")
    assert checksum == key["blind_sha256"]
    results = {}
    for name in ["rater1","rater2"]:
        review = load(name)
        assert review["sha256"] == checksum
        assert [g["id"] for g in review["dialogues"]] == [g["id"] for g in packet["dialogues"]]
        scores = {"before":[], "after":[]}
        choices = []
        for row in review["dialogues"]:
            codes = key["assignments"][row["id"]]
            for label in ["A","B"]:
                assert len(row[label]) == 4 and all(v in (0,1,2) for v in row[label])
                scores[codes[label]].extend(row[label])
            assert row["pick"] in ("A","B","tie")
            choices.append(codes.get(row["pick"], "tie"))
        results[name] = dict(preferences=Counter(choices), decisions=choices)
        for system, ratings in scores.items():
            results[name][system] = dict(distribution=Counter(ratings), mean=sum(ratings)/len(ratings),
                                        followup_mean=sum(v for j,v in enumerate(ratings) if j%4)/90,
                                        scores=ratings)
        print(name,Counter(choices),{s:Counter(v) for s,v in scores.items()})
    combined = dict(same_pick=sum(x==y for x,y in zip(results["rater1"]["decisions"],results["rater2"]["decisions"])))
    for side in ("before", "after"):
        a,b=[r[side]["scores"] for r in results.values()]
        combined[side]=dict(mean=sum(a+b)/240, same_score=sum(x==y for x,y in zip(a,b)),
                            both_responsive=sum(x==y==2 for x,y in zip(a,b)),
                            both_missed=sum(x==y==0 for x,y in zip(a,b)))
    print(combined)
    (OUT/"ratings.json").write_text(json.dumps(dict(aggregate=combined,details=results),indent=2)+"\n")


if __name__=="__main__":
    main()
