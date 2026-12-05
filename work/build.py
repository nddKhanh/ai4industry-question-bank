"""Build input.jsonl, gold.jsonl, review.md and manifest.json from work/authoring/*.jsonl."""
import collections
import hashlib
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "work" / "authoring"
OUT = ROOT / "benchmark"
Q_DIR = OUT / "questions"  # the only folder the RAG team downloads
A_DIR = OUT / "answers"  # gold and review, never given to the RAG team
PDF = ROOT / "Data-AI4I-Hackathon.pdf"
NS = "KHANH"
SEED = 20261205
PAGE_OFFSET = 15  # pdf_page = printed_page + 15 for the book body
TYPES = {"sc": "single_choice", "mc": "multiple_choice", "tf": "true_false"}
MC_NOTE = "Chọn tất cả phương án đúng"


def check(r, errs):
    k = r.get("k", "?")
    for f in ("k", "t", "lv", "rules", "sec", "q", "opt", "ans", "expl", "ev", "why", "mod"):
        if f not in r:
            errs.append(f"{k}: thiếu trường {f}")
    t = r.get("t")
    opt, ans = r.get("opt", {}), r.get("ans", [])
    if t not in TYPES:
        errs.append(f"{k}: loại không hợp lệ {t}")
    if t == "tf":
        if opt != {"A": "Đúng", "B": "Sai"} or len(ans) != 1:
            errs.append(f"{k}: true_false phải có A=Đúng, B=Sai và 1 đáp án")
    else:
        if sorted(opt) != ["A", "B", "C", "D"]:
            errs.append(f"{k}: cần đủ 4 phương án A-D")
        if t == "sc" and len(ans) != 1:
            errs.append(f"{k}: single_choice cần đúng 1 đáp án")
        if t == "mc":
            if not 2 <= len(ans) <= 3:
                errs.append(f"{k}: multiple_choice cần 2-3 đáp án")
            if MC_NOTE not in r.get("q", ""):
                errs.append(f"{k}: câu nhiều đáp án phải ghi '{MC_NOTE}'")
        if len(set(opt.values())) != len(opt):
            errs.append(f"{k}: có phương án trùng nhau")
    if any(a not in opt for a in ans):
        errs.append(f"{k}: đáp án không nằm trong phương án")
    for o in opt:
        if o not in ans and o not in r.get("why", {}):
            errs.append(f"{k}: thiếu lý do sai cho phương án {o}")
    if not 1 <= r.get("lv", 0) <= 5:
        errs.append(f"{k}: level ngoài 1-5")
    for e in r.get("ev", []):
        if not 16 <= e.get("p", 0) <= 271 or not e.get("quote"):
            errs.append(f"{k}: evidence thiếu trang hợp lệ hoặc trích dẫn")


def main():
    rows, errs = [], []
    for f in sorted(SRC.glob("*.jsonl")):
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as ex:
                    errs.append(f"{f.name}:{n}: JSON lỗi {ex}")
    keys = collections.Counter(r.get("k") for r in rows)
    errs += [f"{k}: trùng khóa" for k, c in keys.items() if c > 1]
    for r in rows:
        check(r, errs)
    if errs:
        print("\n".join(errs))
        sys.exit(1)

    # Blind-solver results (work/verify/*.jsonl): a question is verified when the solver picked exactly the gold options.
    solved = {}
    for f in sorted((ROOT / "work" / "verify").glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                v = json.loads(line)
                solved[v["k"]] = v
    for r in rows:
        v = solved.get(r["k"])
        r["_verified"] = bool(v) and sorted(v["answer_text"]) == sorted(r["opt"][a] for a in r["ans"])

    rng = random.Random(SEED)
    for r in rows:
        if r["t"] == "tf" or r.get("keep_order"):
            continue
        letters = list(r["opt"])
        perm = letters[:]
        rng.shuffle(perm)  # new letter letters[i] takes old option perm[i]
        old_to_new = {old: new for new, old in zip(letters, perm)}
        r["opt"] = {new: r["opt"][old] for new, old in zip(letters, perm)}
        r["ans"] = sorted(old_to_new[a] for a in r["ans"])
        r["why"] = dict(sorted((old_to_new[o], w) for o, w in r["why"].items()))

    for d in (Q_DIR, A_DIR):
        d.mkdir(parents=True, exist_ok=True)
    inputs, golds, review = [], [], ["# Bảng rà soát câu hỏi", "",
                                    f"Trang PDF = trang in + {PAGE_OFFSET}. Ảnh trang ở `work/pages/pNNN.png`.", ""]
    for i, r in enumerate(rows, 1):
        qid = f"{NS}-Q-{i:06d}"
        qtype = TYPES[r["t"]]
        inputs.append({"id": qid, "question": r["q"], "options": r["opt"], "question_type": qtype})
        evs = []
        for j, e in enumerate(r["ev"], 1):
            evs.append({"evidence_id": f"EV-{qid}-{j}", "pdf_page": e["p"],
                        "printed_page": str(e["p"] - PAGE_OFFSET), "section": r["sec"],
                        "anchor": e.get("anchor", ""), "evidence_type": e.get("type", r["mod"][0]),
                        "support": e["quote"]})
        golds.append({
            "id": qid, "source_key": r["k"], "family_id": r.get("family"), "template_id": None,
            "parent_id": None, "transformation": None, "knowledge_ids": [],
            "chapter": int(r["sec"].split(".")[0]), "section": r["sec"], "level": r["lv"],
            "question_type": qtype, "answerability": "answerable",
            "reasoning_steps": r.get("steps", 1), "evidence_hops": len({e["p"] for e in r["ev"]}) if r["lv"] >= 4 else 1,
            "reasoning_type": "calculation" if r.get("calc") else "lookup" if r["lv"] == 1 else "reasoning",
            "correct_answers": r["ans"], "canonical_answers": [r["opt"][a] for a in r["ans"]],
            "explanation": r["expl"], "evidence": evs,
            "minimal_evidence_sets": [[e["evidence_id"] for e in evs]],
            "option_verdicts": {o: ({"correct": True, "reason": r["expl"]} if o in r["ans"]
                                    else {"correct": False, "reason": r["why"][o]}) for o in r["opt"]},
            "rule_ids": r["rules"], "modality": r["mod"], "calculation": r.get("calc"),
            "suite": "core", "split": "unassigned",
            "status": "verified" if r["_verified"] else "pending_review", "verified": r["_verified"],
            "generator": "claude-opus-5-5 (đọc ảnh scan)",
            "verifier": "claude-opus-5-5, solver độc lập không thấy gold" if r["_verified"] else None,
            "reviewer": "claude-opus-5-5, thay người duyệt theo yêu cầu chủ ngân hàng" if r["_verified"] else None,
            "revision": 1,
        })
        review += [f"## {qid} · `{r['k']}` · L{r['lv']} · {qtype} · mục {r['sec']}", "", r["q"], ""]
        review += [f"- **{o}.** {v}{'  ✅' if o in r['ans'] else ''}" for o, v in r["opt"].items()]
        review += ["", f"**Đáp án:** {', '.join(r['ans'])}. {r['expl']}", ""]
        for e in r["ev"]:
            review.append(f"- Trang PDF {e['p']} (trang in {e['p'] - PAGE_OFFSET}): \"{e['quote']}\"")
        check_line = "- [x] Solver độc lập giải khớp đáp án" if r["_verified"] else "- [ ] Đã đối chiếu với ảnh trang"
        review += [""] + [f"- Sai {o}: {w}" for o, w in r["why"].items()] + ["", check_line, ""]

    def dump(path, items):
        path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items), encoding="utf-8")

    dump(Q_DIR / "input.jsonl", inputs)
    dump(A_DIR / "gold.jsonl", golds)
    (A_DIR / "review.md").write_text("\n".join(review), encoding="utf-8")
    stats = {
        "total": len(rows),
        "by_level": dict(sorted(collections.Counter(f"L{r['lv']}" for r in rows).items())),
        "verified": sum(r["_verified"] for r in rows),
        "by_type": dict(collections.Counter(TYPES[r["t"]] for r in rows)),
        "by_chapter": dict(sorted(collections.Counter(r["sec"].split(".")[0] for r in rows).items())),
        "answer_letters": dict(sorted(collections.Counter(a for r in rows if r["t"] != "tf" for a in r["ans"]).items())),
        # Share of single_choice whose correct option is (one of) the longest; keep near 25%.
        "sc_correct_is_longest_pct": round(100 * sum(
            len(r["opt"][r["ans"][0]]) >= max(map(len, r["opt"].values()))
            for r in rows if r["t"] == "sc") / max(1, sum(r["t"] == "sc" for r in rows))),
    }
    manifest = {"namespace": NS, "schema_version": "README 1.1",
                "pdf": PDF.name, "pdf_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
                "generator": "claude-opus-5-5, đọc ảnh trang scan 100 dpi, không dùng ngân hàng câu hỏi khác", "option_shuffle_seed": SEED,
                "status": "pending_review", "stats": stats}
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
