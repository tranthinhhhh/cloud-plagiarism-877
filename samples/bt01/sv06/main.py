def sieve(limit):
    ok = [True] * (limit + 1)
    ok[0] = False
    if limit >= 1:
        ok[1] = False
    q = 2
    while q * q <= limit:
        if ok[q]:
            for j in range(q * q, limit + 1, q):
                ok[j] = False
        q += 1
    return [x for x in range(limit + 1) if ok[x]]


if __name__ == "__main__":
    limit = int(input("Nhap so: "))
    result = sieve(limit)
    print("So luong so nguyen to:", len(result))
    print("Tong cac so:", sum(result))
    print("Lon nhat:", result[-1] if result else None)
