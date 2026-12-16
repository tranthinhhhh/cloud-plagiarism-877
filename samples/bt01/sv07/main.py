def prime(v):
    return v > 1 and not any(v % t == 0 for t in range(2, int(v ** 0.5) + 1))


def main():
    n = int(input("Enter n: "))
    ps = [v for v in range(n + 1) if prime(v)]
    print(f"{len(ps)} primes, sum {sum(ps)}, max {max(ps) if ps else 'none'}")


main()
