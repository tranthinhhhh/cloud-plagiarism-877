# Sang Eratosthenes
def sang(n):
    danh_dau = [True] * (n + 1)
    danh_dau[0] = False
    if n >= 1:
        danh_dau[1] = False
    p = 2
    while p * p <= n:
        if danh_dau[p]:
            for boi in range(p * p, n + 1, p):
                danh_dau[boi] = False
        p += 1
    return [i for i in range(n + 1) if danh_dau[i]]


if __name__ == "__main__":
    n = int(input("n = "))
    primes = sang(n)
    print("count =", len(primes))
    print("sum =", sum(primes))
    print("max =", primes[-1] if primes else None)
