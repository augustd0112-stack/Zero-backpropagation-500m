"""Build the V4 report offline from frozen measurements and saved ratings."""
from pathlib import Path
import json
from v4_freeze import verify, OUT


def read(name, directory=OUT):
    return json.loads((directory / (name + ".json")).read_bytes())


def old(name):
    return read(name, Path("v3_results"))


def score(row):
    n = row.get('n', row.get('total', row.get('count')))
    k = row['correct']
    return f"{k:,}/{n:,} ({k/n:.2%})"


def main():
    frozen = verify()
    weights = frozen['sha256']['models/v4-500m.npz']
    params = frozen['models']['v4-500m']
    lines = []
    def add(s=""):
        lines.append(s)
    def table(headers, rows):
        add()
        add('| ' + ' | '.join(headers) + ' |')
        add('|---' + '|---:'*(len(headers)-1) + '|')
        for row in rows:
            add('| ' + ' | '.join(map(str,row)) + ' |')
        add()
    def load(profile, suite):
        data = read(profile + "-" + suite)
        s = data['summary']
        assert s['model_sha256'] == frozen['sha256']['models/'+profile+'.npz']
        assert s['n'] == len(data['cases'])
        assert s['correct'] == sum(r['ok'] for r in data['cases'])
        assert s['correct'] == sum(c['correct'] for c in data['categories'].values())
        return data
    v4 = {k:load("v4-500m",k) for k in "reasoning stress svamp legacy regression bbh gsm".split()}
    v3 = {k:load("v3-500m",k) for k in "reasoning stress svamp".split()}
    b3 = old("v3-500m-bbh")
    legacy = old("regression")
    models = old("reasoning")["models"]
    add("# Zero-backpropagation-500m V4 | Evaluation")
    add()
    add("**Strong on some formal tasks, weak on broad language.** V4 gained on constrained ordering, tracking swaps and sorting. It still missed most fresh English problems. A class-leading general model has not been demonstrated.")
    add()
    add("See the [guide and reproduction commands](V4.md), [source and weight hashes](v4_results/freeze.json) and [raw records](v4_results/). All V4 scores below are for the frozen full model unless labeled otherwise.")
    a,b = v3["reasoning"],v4["reasoning"]
    rows = []
    for label,key in [("Fresh English reasoning","reasoning"),("Structured regression","stress"),
                      ("[SVAMP](https://github.com/arkilpatel/SVAMP)","svamp")]:
        rows.append([label,score(v3[key]["summary"]),score(v4[key]["summary"])])
    rows.extend([
        ["[GSM8K](https://github.com/openai/grade-school-math) test", score(old("v3-500m-gsm")["summary"]),score(v4["gsm"]["summary"])],
        ["[BIG-Bench Hard](https://github.com/suzgunmirac/BIG-Bench-Hard) pooled",score(b3["summary"]),score(v4["bbh"]["summary"])],
        ["BBH mean over 27 tasks",f"{b3['summary']['macro']:.2%}",f"{v4['bbh']['summary']['macro']:.2%}"],
        ["V3 English regression",score(models["v3"]),score(v4["regression"]["summary"])],
        *[["Legacy " + k, score(v), score(v4["legacy"]["categories"][k])] for k,v in legacy.items()]])
    table(["Suite","V3","V4"],rows)
    add("The first three V3 comparisons were rerun with the V4 harness. The remaining V3 figures come from the archived V3 evaluations. The two legacy suites together fell from 297 to 292 correct out of 334. Each suite measures a different ability. There is no combined intelligence score.")
    add()
    add("### Test design")
    add()
    add("The fresh suite was authored separately and pinned by hash before scoring. It includes 180 problems across 15 categories and 30 four-turn conversations. One session per problem or conversation. Only raw prompts enter inference. The English scorer ignores case, spacing and final punctuation. It can reject a correct paraphrase. Structured tests use case-insensitive exact answers. Public tests use raw inputs with zero demonstrations. BBH uses the entire answer after case and whitespace normalization. SVAMP and GSM8K require the entire answer to be numeric and equal in value. Explanations are excluded from scoring.")
    add()
    add("The older and public tasks are familiar task families, including ones covered by the circuit design. Treat those as capability tests. They cannot establish blind generalization. The compiler has no answer file input. No weights were fit, and the production hashes were checked again after scoring. This does not establish a lack of prior familiarity with public tasks.")
    add()
    add("For scale, the [SmolLM2 comparison](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct#instruction-model) lists SmolLM2-360M-Instruct and Qwen2.5-0.5B-Instruct at 27.3% and 30.7% on 3-shot BBH, and 7.43% and 26.8% on 5-shot GSM8K. The prompts, demonstrations, model types and scoring protocols differ. Those published results cannot rank V4 against either trained model. Neither model ran here.")
    add()
    add("## Fresh English reasoning")
    def split(label,left,right,field="categories"):
        def order(k): return int(k) if k.isnumeric() else k
        table([label,"V3","V4"],[(k.replace('_',' '),score(left[field][k]),score(right[field][k])) for k in sorted(right[field],key=order)])
    split("Category",a,b)
    split("Author-assigned depth",a,b,"depths")
    changed = [(x["ok"],y["ok"]) for x,y in zip(a["cases"],b["cases"],strict=True)]
    add(f"With identical prompts, {changed.count((False,True))} cases switched to correct and {changed.count((True,False))} switched to incorrect. Depth is a property of the problem generator. It does not count internal neural updates.")
    add()
    add("### Controls")
    base = read("baselines")
    table(["Control","Exact","Invalid replies"],[(k,score(base[key]),base[key]["invalid"]) for k,key in
        [("Expression calculator and simple retrieval","rules"),("V4 compact, dense","small"),("V4 compact, randomized","random_small")]])
    add("The rule baseline joins turns into one string. The randomized control preserves network topology and weight magnitudes, randomizes synapse and attention signs and resamples gate thresholds. It often generates undecodable token IDs, counted as incorrect. This weak control tests the need for constructed weights. It gives no comparison to a trained model.")
    add()
    add("## Conversation quality")
    ratings = read("ratings")
    agg = ratings["aggregate"]
    table(["Blind reviewer","V3 preferred","Tie","V4 preferred","V3 follow-up / 2","V4 follow-up / 2"],
          [(name,*[rec["preferences"][k] for k in ("before","tie","after")],
            *[f"{rec[k]['followup_mean']:.3f}" for k in ("before","after")]) for name,rec in ratings["details"].items()])
    table(["Version","Mean / 2","Both scored 2","Both scored 0"],[(name,f"{agg[k]['mean']:.3f}",f"{agg[k]['both_responsive']}/120",f"{agg[k]['both_missed']}/120") for k,name in [("before","V3"),("after","V4")]])
    add(f"Two AI reviewers separately scored the same anonymized A/B conversations, with randomized positions, after inference. They agreed on {agg['same_pick']}/30 preferences. They scored each turn from 0 for a miss, through 1 for a generic or weak response, to 2 for a specific, coherent and natural reply. These are subjective ratings from agents of the same family. No human raters participated. Follow-ups are turns two through four. See the [packet](v4_results/blind.json) and [scores](v4_results/ratings.json).")
    add()
    add("## Reasoning display")
    add()
    checks = read("checks")["summary"]
    trace = read("trace_audit")
    t,c = [trace[k]["summary"] for k in ("reasoning","chat")]
    add(f"On {checks['n']} arithmetic probes, {checks['correct']} answers were correct and {checks['supported']} met the trace check. There were {checks['equations']} displayed equations and {checks['invalid_chains']} chains with an invalid equation. This set has 240 generated expressions of a common form and five error cases. The test checks each recognized equation independently and compares the last result to the answer. It checks for a diagnostic on the error cases. This targeted test measures arithmetic.")
    add()
    add(f"On replay, each of the {t['turns']+c['turns']} answers matched its original evaluation record. V4 displayed steps for {t['final_with_steps']}/{t['final_turns']} final English answers and {c['with_steps']}/{c['turns']} casual chat turns. Only {t['correct_with_steps']}/{t['final_with_steps']} traced English answers and {t['correct_without_steps']}/{t['final_turns']-t['final_with_steps']} untraced answers matched their keys. Of {t['equations']} arithmetic lines in that replay, {t['bad_equations']} failed independent numeric checks. A valid equation does not establish a valid interpretation.")
    add()
    failure = next(r for r in trace["reasoning"]["rows"] if r["equations"] and r["ok"] is False)
    item = b["cases"][failure["case"]]
    add("> " + item["input"][-1])
    add()
    add("V4 displayed " + ", ".join("`"+s+"`" for s in failure["steps"]) + f". It returned **{item['replies'][-1]}**. The expected answer is **{item['key']}**. Two rolls per tray were stuck, leaving 5 × (9 − 2) − 1. V4 lost the per-tray relationship and the direction of the change.")
    add()
    add("## Capacity and measured speed")
    add()
    controls = [read("control_"+name)["summary"] for name in ("full","small","reset")]
    table(["CPU run","Load (s)","Median (ms)","p95 (ms)","Replies/s","Peak MiB","Same as full"],
        [(r["model"],f"{r['load_seconds']:.2f}",f"{r['median_ms']:.2f}",f"{r['p95_ms']:.2f}",f"{r['throughput']:.1f}",f"{r['peak_wset']/2**20:.1f}",f"{r['equal_to_full']}/120") for r in controls])
    add("Single-session inference on an AMD Ryzen 9 9950X, one process per run, using the same 120 short chat turns. Timing covers the reply call including readout. It excludes app extraction, GUI, resets and model load. Peak process working set includes load. Reset clears the full model before each turn. Changes in replies demonstrate state dependence, with no implication of correctness.")
    add()
    add(f"The compact version uses {frozen['models']['v4-small']['parameters']:,} parameters, {params['parameters']/frozen['models']['v4-small']['parameters']:.1f} times fewer than the full network. It tied on the fresh English suite and reproduced the short chat outputs. The extra capacity primarily buys memory. After 110 filler messages, the full version said “{controls[0]['recall_110']}” The compact version said “{controls[1]['recall_110']}”")
    add()
    contexts = read("context")["rows"]
    mem = read("retention")
    add(f"The same two-hop comparison and its reverse were correct on {sum(x['exact'] is True for x in contexts)}/8 probes padded with a repeated word to 64, 512, 1,536 and 3,072 input tokens. A 3,073-token message was rejected. The longest accepted messages took {contexts[-3]['seconds']:.2f} and {contexts[-2]['seconds']:.2f} seconds under concurrent load. This says little about comprehension of long documents.")
    add()
    add(f"{sum(r['ok'] for r in mem['probes'][:-1])}/5 selected memory checks passed after {mem['real_filler_turns']} actual filler turns. A separate synthetic check placed one recorded excerpt at row {mem['injected_age_index']+1:,} and recovered it. No complete conversation of that length was tested. The appendix [retention.json](v4_results/retention.json) distinguishes the two.")
    add()
    add("## Task breakdowns")
    split("Structured regression family",v3["stress"],v4["stress"])
    split("Expression height or chain length",v3["stress"],v4["stress"],"depths")
    split("SVAMP source label",v3["svamp"],v4["svamp"])
    add("The original division labels include one spelling variant. No relabeling was applied.")
    add()
    cats=v4["bbh"]["categories"]
    add(f"BBH had {sum(v['correct']==0 for v in cats.values())} tasks with zero correct. Perfect scores in several formal tasks coexist with those misses. Multiple-choice questions can also be missed when the answer is rendered in the wrong format.")
    table(["BBH task","V3","V4"],[(k.replace('_',' '),score(b3["tasks"][k]),score(v)) for k,v in cats.items()])
    add("## Integrity and implementation checks")
    add()
    assert all(c["match"] for c in read("rebuild")["results"].values())
    assert read("app")["reasoning_toggle"]
    add(f"Both archives reproduced byte for byte in a temporary folder containing construction source only. Full weights SHA-256 `{weights}`. [Rebuild log](v4_results/rebuild.json). The hidden desktop test checked recall and reset and verified that hiding and reopening one reasoning panel preserved the answer and earlier sections.")
    add()
    info = read("check")["summary"]
    add(f"In {info['dialogs']} development conversations, dense and conditionally scheduled inference differed on {info['mismatches']}/{info['turns']} turns for replies, two persistent state arrays, history and recall index. Median times were {info['median_dense_ms']:.2f} ms dense and {info['median_sparse_ms']:.2f} ms conditional. The compact schedule check also had {read('compact-check')['summary']['mismatches']} mismatches. This is sampled equivalence. The reference path does not render steps.")
    add()
    gate = read("gates")
    gpu = read("gpu")
    assert gate["passed"] and gpu["passed"]
    add(f"The AMD Radeon AI PRO R9700 and RX 7900 XT each agreed with a CPU reference on {gate['checks_per_gpu']:,} isolated threshold outputs across {gate['patterns']} random binary inputs. Each also matched {gpu['checks_per_backend']['scores']:,} attention scores, {gpu['checks_per_backend']['winners']} winners, {gpu['checks_per_backend']['projected_bits']:,} readout bits and {gpu['checks_per_backend']['shifted_bits']:,} shift bits on synthetic histories. These are component checks. The shipping chat runs on CPU.")
    add()
    add("The largest outstanding problems are interpretation across paraphrases, connecting quantities to events, tracking references, broad knowledge and producing useful original replies. A larger memory alone did not fix these failures.")
    Path("V4_RESULTS.md").write_bytes(("\n".join(lines)+"\n").encode("utf8"))
    print("Verified records and wrote V4_RESULTS.md")


if __name__ == "__main__":
    main()
