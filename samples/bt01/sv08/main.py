def la_so_nguyen_to(m):
    if m <= 1:
        return False
    i = 2
    while i * i <= m:
        if m % i == 0:
            return False
        i = i + 1
    return True


def thong_ke(n):
    tong = 0
    dem = 0
    lon_nhat = None
    for so in range(n, 1, -1):
        if la_so_nguyen_to(so):
            if lon_nhat is None:
                lon_nhat = so
            dem += 1
            tong += so
    return dem, tong, lon_nhat


ket_qua = thong_ke(int(input("n? ")))
print("dem=%d tong=%d max=%s" % ket_qua)
