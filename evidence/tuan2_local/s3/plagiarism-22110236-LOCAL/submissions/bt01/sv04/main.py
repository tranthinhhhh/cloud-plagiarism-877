def la_so_nguyen_to(m):
    if m <= 1:
        return False
    i = 2
    while i * i <= m:
        if m % i == 0:
            return False
        i = i + 1
    return True


n = int(input())
ds = []
k = 2
while k <= n:
    if la_so_nguyen_to(k):
        ds.append(k)
    k = k + 1

if len(ds) > 0:
    print(len(ds), sum(ds), ds[-1])
else:
    print(0, 0, "khong co")
