"""Kiểm thử bộ so sánh: python3 -m unittest discover -s tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from plagiarism.tokenizer import tokenize
from plagiarism.winnowing import fingerprint, kgram_hashes, winnow, K, W
from plagiarism.compare import similarity

A = """
def tong(a, b):
    # cong hai so
    s = a + b
    for i in range(10):
        s += i * 2
    return s
"""
# chỉ đổi tên biến, chú thích, khoảng trắng
B = """
def add(x,y):
    '''tinh tong'''
    total=x+y
    for k in range(99):
        total+=k*7
    return total
"""
C = """
class Stack:
    def __init__(self):
        self.items = []
    def push(self, v):
        self.items.append(v)
    def pop(self):
        return self.items.pop()
"""


class TestTokenizer(unittest.TestCase):
    def test_doi_ten_bien_khong_doi_token(self):
        self.assertEqual([t for t, _ in tokenize(A)], [t for t, _ in tokenize(B, "python")])

    def test_bo_chu_thich_giu_so_dong(self):
        toks = tokenize("x = 1  # chu thich\n/* khong phai python */\ny = 2", "python")
        self.assertNotIn("chu", [t for t, _ in toks])
        self.assertEqual(toks[-1][1], 3)

    def test_c_bo_chu_thich_khoi(self):
        toks = tokenize("int a; /* x\ny */ int b;", "c")
        self.assertEqual([t for t, _ in toks], ["int", "V", ";", "int", "V", ";"])
        self.assertEqual(toks[-1][1], 2)


class TestWinnowing(unittest.TestCase):
    def test_moi_cua_so_co_dau_van_tay(self):
        hashes = kgram_hashes(tokenize(C))
        picked = {id(h) for h in winnow(hashes)}
        for s in range(len(hashes) - W + 1):
            self.assertTrue(any(id(h) in picked for h in hashes[s:s + W]))

    def test_bai_ngan(self):
        self.assertEqual(fingerprint([("V", 1)]), [])
        self.assertEqual(fingerprint(tokenize("x = y + 1")), [])  # ngắn hơn K token
        self.assertEqual(len(fingerprint(tokenize("x = y + 1\nz = x * 2 - y"))), 1)


class TestSimilarity(unittest.TestCase):
    def test_chep_doi_ten_bang_100(self):
        self.assertEqual(similarity(fingerprint(tokenize(A)), fingerprint(tokenize(B)))["score"], 1.0)

    def test_khac_nhau_thap(self):
        self.assertLess(similarity(fingerprint(tokenize(A)), fingerprint(tokenize(C)))["score"], 0.3)

    def test_rong(self):
        self.assertEqual(similarity([], fingerprint(tokenize(A)))["score"], 0.0)


if __name__ == "__main__":
    unittest.main()
