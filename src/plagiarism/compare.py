"""So sánh dấu vân tay của hai bài và tìm các đoạn dòng trùng nhau."""


def _merge(ranges):
    """Gộp các khoảng dòng chồng hoặc sát nhau."""
    out = []
    for a, b in sorted(ranges):
        if out and a <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def similarity(fp_a, fp_b):
    """fp_*: list [hash, dòng_đầu, dòng_cuối].

    Trả về dict:
      score    = số dấu vân tay chung / số dấu vân tay của bài NGẮN hơn (độ "chứa"),
                 bắt được cả trường hợp chép một phần bài dài.
      jaccard  = chung / hợp.
      lines_a, lines_b = các khoảng dòng trùng để tô sáng.
    """
    set_a = {h for h, _, _ in fp_a}
    set_b = {h for h, _, _ in fp_b}
    common = set_a & set_b
    if not set_a or not set_b:
        return {"score": 0.0, "jaccard": 0.0, "common": 0, "lines_a": [], "lines_b": []}
    score = len(common) / min(len(set_a), len(set_b))
    jaccard = len(common) / len(set_a | set_b)
    lines_a = _merge([(s, e) for h, s, e in fp_a if h in common])
    lines_b = _merge([(s, e) for h, s, e in fp_b if h in common])
    return {
        "score": round(score, 4),
        "jaccard": round(jaccard, 4),
        "common": len(common),
        "lines_a": lines_a,
        "lines_b": lines_b,
    }


def compare_all(fingerprints, threshold=0.25):
    """fingerprints: dict studentId -> list dấu vân tay. Trả về list cặp, sắp theo score giảm dần."""
    ids = sorted(fingerprints)
    pairs = []
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = ids[i], ids[j]
            r = similarity(fingerprints[a], fingerprints[b])
            r.update({"a": a, "b": b, "pairId": a + "#" + b, "suspect": r["score"] >= threshold})
            pairs.append(r)
    pairs.sort(key=lambda p: -p["score"])
    return pairs
