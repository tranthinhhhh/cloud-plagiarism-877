"""Chuẩn hoá mã nguồn thành dãy token để so sánh.

Ý tưởng: hai bài chép nhau thường chỉ đổi tên biến, đổi chú thích, đổi khoảng trắng.
Vì vậy ta bỏ chú thích và khoảng trắng, thay mọi tên biến/hàm bằng "V",
mọi chuỗi bằng "S", mọi số bằng "N"; giữ nguyên từ khoá và toán tử.
Mỗi token nhớ số dòng gốc để sau này tô sáng đoạn trùng.
"""
import re

KEYWORDS = {
    "python": set(
        "False None True and as assert async await break class continue def del elif else except "
        "finally for from global if import in is lambda nonlocal not or pass raise return try while "
        "with yield print range len".split()
    ),
    "c": set(
        "auto break case char const continue default do double else enum extern float for goto if "
        "int long register return short signed sizeof static struct switch typedef union unsigned "
        "void volatile while bool true false class public private protected new delete this "
        "namespace using template typename include printf scanf cout cin endl std string vector".split()
    ),
    "java": set(
        "abstract assert boolean break byte case catch char class const continue default do double "
        "else enum extends final finally float for if implements import instanceof int interface "
        "long native new package private protected public return short static super switch "
        "synchronized this throw throws try void volatile while true false null String System out "
        "println print Scanner".split()
    ),
}

EXT_LANG = {
    ".py": "python",
    ".c": "c", ".h": "c", ".cpp": "c", ".cc": "c", ".hpp": "c",
    ".java": "java",
}

_TOKEN_RE = re.compile(
    r"""
    (?P<string>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')
  | (?P<number>\b\d+(?:\.\d+)?\b)
  | (?P<ident>[A-Za-z_]\w*)
  | (?P<op>==|!=|<=|>=|\+\+|--|&&|\|\||->|\+=|-=|\*=|/=|//|\*\*|<<|>>|[{}()\[\];:,.+\-*/%<>=!&|^~?])
    """,
    re.VERBOSE,
)


def language_of(filename):
    for ext, lang in EXT_LANG.items():
        if filename.lower().endswith(ext):
            return lang
    return "c"  # mặc định: cú pháp kiểu C


def _strip_comments(code, lang):
    """Thay chú thích bằng khoảng trắng nhưng GIỮ ký tự xuống dòng, để số dòng không lệch."""
    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))

    if lang == "python":
        code = re.sub(r'("""|\'\'\')[\s\S]*?\1', blank, code)  # docstring
        code = re.sub(r"#[^\n]*", blank, code)
    else:
        code = re.sub(r"/\*[\s\S]*?\*/", blank, code)
        code = re.sub(r"//[^\n]*", blank, code)
        code = re.sub(r"^\s*#\s*include[^\n]*", blank, code, flags=re.M)
    return code


def tokenize(code, lang="python"):
    """Trả về danh sách (token_chuẩn_hoá, số_dòng)."""
    kw = KEYWORDS.get(lang, KEYWORDS["c"])
    code = _strip_comments(code, lang)
    tokens = []
    line_starts = [0] + [m.end() for m in re.finditer(r"\n", code)]

    def line_of(pos):
        lo, hi = 0, len(line_starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if line_starts[mid] <= pos:
                lo = mid
            else:
                hi = mid - 1
        return lo + 1

    for m in _TOKEN_RE.finditer(code):
        kind = m.lastgroup
        text = m.group(0)
        if kind == "string":
            norm = "S"
        elif kind == "number":
            norm = "N"
        elif kind == "ident":
            norm = text if text in kw else "V"
        else:
            norm = text
        tokens.append((norm, line_of(m.start())))
    return tokens
