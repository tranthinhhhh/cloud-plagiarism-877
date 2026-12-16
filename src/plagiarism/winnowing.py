"""Thuật toán winnowing (Schleimer, Wilkerson, Aiken 2003 — nền tảng của MOSS).

1. Ghép K token liên tiếp thành một k-gram, băm mỗi k-gram ra một số.
2. Trượt cửa sổ gồm W giá trị băm liên tiếp; trong mỗi cửa sổ giữ giá trị NHỎ NHẤT
   (hoà thì lấy cái bên phải nhất). Tập giá trị được giữ là "dấu vân tay".
Bảo đảm: mọi đoạn trùng dài ít nhất W + K - 1 token đều có ít nhất một dấu vân tay chung.
"""
import hashlib

K = 10  # số token trong một k-gram (khoảng 1–2 dòng code; thử 5, 8, 10, 12 trên bộ mẫu bt01, 10 tách rõ nhất)
W = 5   # độ rộng cửa sổ → mọi đoạn trùng dài từ W + K - 1 = 14 token đều bị bắt


def _hash(text):
    return int.from_bytes(hashlib.md5(text.encode("utf-8")).digest()[:4], "big")


def kgram_hashes(tokens, k=K):
    """tokens: list (token, dòng). Trả về list (hash, dòng_đầu, dòng_cuối)."""
    out = []
    for i in range(len(tokens) - k + 1):
        gram = tokens[i:i + k]
        out.append((_hash(" ".join(t for t, _ in gram)), gram[0][1], gram[-1][1]))
    return out


def winnow(hashes, w=W):
    """Chọn dấu vân tay. Trả về list (hash, dòng_đầu, dòng_cuối), không lặp vị trí."""
    if not hashes:
        return []
    if len(hashes) <= w:
        i = min(range(len(hashes)), key=lambda j: (hashes[j][0], -j))
        return [hashes[i]]
    picked, last = [], -1
    for start in range(len(hashes) - w + 1):
        window = range(start, start + w)
        i = min(window, key=lambda j: (hashes[j][0], -j))
        if i != last:
            picked.append(hashes[i])
            last = i
    return picked


def fingerprint(tokens, k=K, w=W):
    return winnow(kgram_hashes(tokens, k), w)
