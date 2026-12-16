import math

# Chuong trinh tim cac so nguyen to
# Tac gia: sinh vien


def kiem_tra_nt(so):
    """Tra ve True neu so la so nguyen to."""
    if so < 2:
        return False
    if so % 2 == 0:
        return so == 2
    can = int(math.sqrt(so))
    uoc = 3
    while uoc <= can:
        if so % uoc == 0:
            return False
        uoc += 2
    return True


def xu_ly(gioi_han):
    dem = 0
    tong = 0
    max_nt = -1
    for k in range(2, gioi_han + 1):
        if kiem_tra_nt(k):
            dem += 1
            tong += k
            max_nt = k
    return dem, tong, max_nt


def chay():
    gioi_han = int(input("Nhap gioi han: "))
    dem, tong, max_nt = xu_ly(gioi_han)
    print("Dem duoc:", dem)
    print("Tong cong:", tong)
    print("So lon nhat:", max_nt)


if __name__ == "__main__":
    chay()
