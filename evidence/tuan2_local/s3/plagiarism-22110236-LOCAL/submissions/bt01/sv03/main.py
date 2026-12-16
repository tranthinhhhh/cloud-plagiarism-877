import math


def solve(n):
    count = 0
    total = 0
    largest = -1
    for i in range(2, n + 1):
        if is_prime(i):
            count += 1
            total += i
            largest = i
    return count, total, largest


def average(total, count):
    if count == 0:
        return 0
    return total / count


def is_prime(x):
    if x < 2:
        return False
    if x % 2 == 0:
        return x == 2
    limit = int(math.sqrt(x))
    d = 3
    while d <= limit:
        if x % d == 0:
            return False
        d += 2
    return True


def main():
    print("=== CHUONG TRINH SO NGUYEN TO ===")
    n = int(input("Nhap n: "))
    count, total, largest = solve(n)
    print("So luong:", count)
    print("Tong:", total)
    print("Lon nhat:", largest)
    print("Trung binh:", average(total, count))
    print("Ket thuc.")


if __name__ == "__main__":
    main()
