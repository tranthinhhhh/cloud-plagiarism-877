"""Xuất báo cáo HTML: trang tổng (danh sách cặp) và trang từng cặp (tô sáng đoạn trùng)."""
import html

CSS = """
body{font-family:Arial,Helvetica,sans-serif;margin:24px;color:#222}
table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:4px 8px;text-align:left}
th{background:#eee}.hi{background:#ffe08a}.sus{color:#b00020;font-weight:bold}
.cols{display:flex;gap:16px}.col{flex:1;min-width:0}
pre{font-size:12px;line-height:1.35;border:1px solid #ccc;padding:6px;overflow-x:auto}
.ln{color:#999;user-select:none;display:inline-block;width:3em}
"""


def _in(ranges, line):
    return any(a <= line <= b for a, b in ranges)


def _code_block(code, ranges):
    rows = []
    for i, line in enumerate(code.splitlines(), 1):
        cls = ' class="hi"' if _in(ranges, i) else ""
        rows.append('<span%s><span class="ln">%d</span>%s</span>' % (cls, i, html.escape(line)))
    return "<pre>" + "\n".join(rows) + "</pre>"


def pair_page(assignment_id, pair, code_a, code_b):
    return (
        "<!DOCTYPE html><html lang='vi'><head><meta charset='utf-8'><title>%s</title><style>%s</style></head><body>"
        "<h2>Bài %s: %s và %s</h2><p>Độ giống: <b>%.0f%%</b> (Jaccard %.0f%%, %d dấu vân tay chung). "
        "Dòng tô vàng là đoạn trùng sau khi bỏ chú thích và đổi tên biến.</p>"
        "<div class='cols'><div class='col'><h3>%s</h3>%s</div><div class='col'><h3>%s</h3>%s</div></div>"
        "<p><a href='index.html'>← Danh sách cặp</a></p></body></html>"
    ) % (
        html.escape(pair["pairId"]), CSS, html.escape(assignment_id), html.escape(pair["a"]), html.escape(pair["b"]),
        pair["score"] * 100, pair["jaccard"] * 100, pair["common"],
        html.escape(pair["a"]), _code_block(code_a, pair["lines_a"]),
        html.escape(pair["b"]), _code_block(code_b, pair["lines_b"]),
    )


def pair_filename(pair):
    return pair["pairId"].replace("#", "__") + ".html"


def index_page(assignment_id, pairs, threshold):
    rows = []
    for p in pairs:
        cls = ' class="sus"' if p["suspect"] else ""
        link = "<a href='%s'>xem</a>" % pair_filename(p) if p["suspect"] else ""
        rows.append("<tr%s><td>%s</td><td>%s</td><td>%.0f%%</td><td>%.0f%%</td><td>%d</td><td>%s</td></tr>" % (
            cls, html.escape(p["a"]), html.escape(p["b"]), p["score"] * 100, p["jaccard"] * 100, p["common"], link))
    n_sus = sum(1 for p in pairs if p["suspect"])
    return (
        "<!DOCTYPE html><html lang='vi'><head><meta charset='utf-8'><title>Báo cáo %s</title><style>%s</style></head><body>"
        "<h2>Báo cáo nghi đạo code — bài %s</h2><p>%d cặp, %d cặp nghi đạo (ngưỡng %.0f%%).</p>"
        "<table><tr><th>Bài A</th><th>Bài B</th><th>Độ giống</th><th>Jaccard</th><th>Dấu vân tay chung</th><th>Chi tiết</th></tr>%s</table>"
        "</body></html>"
    ) % (html.escape(assignment_id), CSS, html.escape(assignment_id), len(pairs), n_sus, threshold * 100, "".join(rows))
