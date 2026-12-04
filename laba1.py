

import os
import time
import math
import csv
import matplotlib.pyplot as plt

os.makedirs("lab1_results", exist_ok=True)


def count_naive(a, b, c):
    count = 0
    for y in range(b):
        result = 1
        for i in range(y):
            result = (result * a) % b
        if result == c:
            count += 1
    return count


def count_fastpow(a, b, c):
    count = 0
    for y in range(b):
        if pow(a, y, b) == c:
            count += 1
    return count


def count_iter(a, b, c):
    count = 0
    result = 1
    for y in range(b):
        if result == c:
            count += 1
        result = result * a % b
    return count


def make_y(b, k=500):
    if b < 2 or k < 2:
        raise ValueError("Invalid b or k")
    return sorted({i * (b - 1) // (k - 1) for i in range(k)})


def count_sp_naive(a, b, c, k=500):
    count = 0
    for y in make_y(b, k):
        result = 1
        for i in range(y):
            result = result * a % b
        if result == c:
            count += 1
    return count


def count_sp_fastpow(a, b, c, k=500):
    count = 0
    for y in make_y(b, k):
        if pow(a, y, b) == c:
            count += 1
    return count


def count_sp_iter(a, b, c, k=500):
    count = 0
    result = 1
    y_values = set(make_y(b, k))
    for y in range(b):
        if y in y_values and result == c:
            count += 1
        result = result * a % b
    return count


def measure(func, *args, repeats=3):
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        func(*args)
        times.append(time.perf_counter() - start)
    return min(times)


def neighbors(a, b, c):
    result = [
        ((a + 1) % b, b, c),
        ((a - 1) % b, b, c),
        (a, b, (c + 1) % b),
        (a, b, (c - 1) % b),
        (a % (b + 1), b + 1, c % (b + 1))
    ]
    if b > 2:
        result.append((a % (b - 1), b - 1, c % (b - 1)))
    return result


def sensitivity(a, b, c, a_new, b_new, c_new, counter=count_iter):
    N_start = counter(a, b, c)
    N_end = counter(a_new, b_new, c_new)
    numerator = abs(N_end - N_start) / max(N_start, 1)
    denominator = max(
        abs(a_new - a) / max(abs(a), 1),
        abs(b_new - b) / max(abs(b), 1),
        abs(c_new - c) / max(abs(c), 1)
    )
    if denominator == 0:
        return None
    return numerator / denominator


def kappa_lab(a, b, c, counter=count_iter):
    values = []
    for a_new, b_new, c_new in neighbors(a, b, c):
        S = sensitivity(a, b, c, a_new, b_new, c_new, counter)
        if S is not None:
            values.append(S)
    return max(values, default=0)


def save_csv(filename, header, rows):
    with open("lab1_results/" + filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


def save_plot(filename):
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("lab1_results/" + filename, dpi=200)
    plt.show()


print("\nРАЗДЕЛ 4. ПРОВЕРКА КОРРЕКТНОСТИ")

tests = [
    (2, 7, 4, 2),
    (2, 7, 3, 0),
    (3, 11, 1, 3),
    (0, 7, 0, 6),
    (0, 7, 1, 1)
]

test_rows = []

for a, b, c, expected in tests:
    n1 = count_naive(a, b, c)
    n2 = count_fastpow(a, b, c)
    n3 = count_iter(a, b, c)
    assert n1 == n2 == n3 == expected
    test_rows.append((a, b, c, n1, n2, n3))
    print(a, b, c, n1, n2, n3, "OK")

save_csv(
    "01_tests.csv",
    ["a", "b", "c", "naive", "fastpow", "iter"],
    test_rows
)


print("\nРАЗДЕЛ 5. СЛОЖНОСТЬ")
print("Full naive: O(b^2)")
print("Full fastpow: O(b log b)")
print("Full iter: O(b)")
print("Sparse naive: O(kb)")
print("Sparse fastpow: O(k log b)")
print("Sparse iter: O(b)")


print("\nРАЗДЕЛ 6. ПОЛНЫЙ ДИАПАЗОН")

b_values = [100, 300, 1000, 3000, 10000]
naive_times = []
fastpow_times = []
iter_times = []

for b in b_values:
    t1 = measure(count_naive, 2, b, 1)
    t2 = measure(count_fastpow, 2, b, 1)
    t3 = measure(count_iter, 2, b, 1)

    naive_times.append(t1)
    fastpow_times.append(t2)
    iter_times.append(t3)

    print(b, t1, t2, t3)

save_csv(
    "02_full_timing.csv",
    ["b", "naive_s", "fastpow_s", "iter_s"],
    zip(b_values, naive_times, fastpow_times, iter_times)
)

plt.figure(figsize=(9, 6))
plt.loglog(b_values, naive_times, marker="o", label="Naive")
plt.loglog(b_values, fastpow_times, marker="o", label="Fastpow")
plt.loglog(b_values, iter_times, marker="o", label="Iter")
plt.xlabel("b")
plt.ylabel("Time (seconds)")
plt.title("Full model: execution time")
plt.legend()
save_plot("01_full_timing.png")


def slope(xs, ys):
    return math.log(ys[-1] / ys[0]) / math.log(xs[-1] / xs[0])


print("Naive slope:", slope(b_values, naive_times))
print("Fastpow slope:", slope(b_values, fastpow_times))
print("Iter slope:", slope(b_values, iter_times))
print("Naive / Iter at b=10000:", naive_times[-1] / iter_times[-1])
print("Naive prediction at b=100000:", naive_times[-1] * 100)


print("\nРАЗДЕЛ 7. ЧУВСТВИТЕЛЬНОСТЬ")

a_values = [2, 3, 5]
small_b_values = [7, 11, 13, 17]

changes_c = []
changes_ab = []

for b in small_b_values:
    for a in a_values:
        for c in range(b):
            N = count_iter(a, b, c)
            N_c_plus = count_iter(a, b, (c + 1) % b)

            changes_c.append((a, b, c, N, N_c_plus))

            a_plus = (a + 1) % b
            a_minus = (a - 1) % b
            b_plus = b + 1
            b_minus = b - 1

            changes_ab.append((
                a, b, c, N,
                count_iter(a_plus, b, c),
                count_iter(a_minus, b, c),
                count_iter(a % b_plus, b_plus, c % b_plus),
                count_iter(a % b_minus, b_minus, c % b_minus)
            ))

save_csv(
    "03_changes_c.csv",
    ["a", "b", "c", "N", "N_c_plus"],
    changes_c
)

save_csv(
    "04_changes_ab.csv",
    ["a", "b", "c", "N", "N_a_plus", "N_a_minus", "N_b_plus", "N_b_minus"],
    changes_ab
)

print("Examples of changes in c:")

examples = [row for row in changes_c if row[3] != row[4]]

for row in examples[:5]:
    print(row)


print("\nKAPPA FOR 10 POINTS")

points = [
    (2, 7, 0),
    (2, 7, 1),
    (2, 7, 4),
    (3, 7, 1),
    (5, 7, 0),
    (2, 11, 1),
    (3, 11, 2),
    (3, 13, 1),
    (5, 13, 5),
    (2, 17, 4)
]

kappa_rows = []

for a, b, c in points:
    N = count_iter(a, b, c)
    kappa = kappa_lab(a, b, c)
    kappa_rows.append((a, b, c, N, kappa))
    print(a, b, c, N, kappa)

save_csv(
    "05_kappa_points.csv",
    ["a", "b", "c", "N", "kappa"],
    kappa_rows
)


print("\nZERO TO POSITIVE")

cases = [
    (2, 7, 0, 2, 7, 1),
    (3, 11, 2, 3, 11, 3),
    (3, 13, 2, 3, 13, 3)
]

case_rows = []

for a, b, c, a_new, b_new, c_new in cases:
    N_start = count_iter(a, b, c)
    N_end = count_iter(a_new, b_new, c_new)
    S = sensitivity(a, b, c, a_new, b_new, c_new)
    case_rows.append((a, b, c, a_new, b_new, c_new, N_start, N_end, S))
    print((a, b, c), (a_new, b_new, c_new), N_start, N_end, S)

save_csv(
    "06_zero_to_positive.csv",
    ["a", "b", "c", "a_new", "b_new", "c_new", "N_start", "N_end", "S"],
    case_rows
)


print("\nFULL SEARCH: b <= 50")

zero_count = 0
multiple_count = 0
max_kappa = 0
max_point = None
N_values = []

for b in range(2, 51):
    for a in range(b):
        for c in range(b):
            N = count_iter(a, b, c)
            N_values.append(N)

            if N == 0:
                zero_count += 1
            if N >= 2:
                multiple_count += 1

            kappa = kappa_lab(a, b, c)

            if kappa > max_kappa:
                max_kappa = kappa
                max_point = (a, b, c)

print("Total:", len(N_values))
print("N = 0:", zero_count)
print("N >= 2:", multiple_count)
print("Max kappa:", max_kappa)
print("Max point:", max_point)
print("Stable point:", (1, 4, 3))
print("Stable kappa:", kappa_lab(1, 4, 3))

plt.figure(figsize=(9, 6))
plt.hist(N_values, bins=range(max(N_values) + 2))
plt.xlabel("N")
plt.ylabel("Number of triples")
plt.title("Distribution of N")
save_plot("02_distribution.png")


print("\nFRACTION OF SENSITIVE POINTS")

fractions = []

for b in range(2, 51):
    changed_points = 0

    for a in range(b):
        for c in range(b):
            N = count_iter(a, b, c)

            if any(
                count_iter(a_new, b_new, c_new) != N
                for a_new, b_new, c_new in neighbors(a, b, c)
            ):
                changed_points += 1

    fraction = changed_points / (b * b)
    fractions.append(fraction)
    print(b, fraction)

save_csv(
    "07_sensitive_fractions.csv",
    ["b", "fraction"],
    zip(range(2, 51), fractions)
)

plt.figure(figsize=(9, 6))
plt.plot(range(2, 51), fractions, marker=".", markersize=4)
plt.xlabel("b")
plt.ylabel("Fraction of sensitive points")
plt.title("Fraction of points with nonzero delta N")
save_plot("03_sensitivity_fraction.png")


print("\nРАЗДЕЛ 8. РАЗРЕЖЕННАЯ МОДЕЛЬ")

sparse_tests = [
    (2, 7, 4),
    (2, 7, 3),
    (3, 11, 1),
    (0, 7, 0),
    (0, 7, 1),
    (2, 1000, 1),
    (3, 10000, 1),
    (5, 100000, 2)
]

for a, b, c in sparse_tests:
    n1 = count_sp_naive(a, b, c)
    n2 = count_sp_fastpow(a, b, c)
    n3 = count_sp_iter(a, b, c)
    assert n1 == n2 == n3
    print(a, b, c, n1, n2, n3, "OK")


print("\nSPARSE TIMING EXPERIMENTS")

b_sparse = [10**3, 10**5, 10**7, 10**9, 10**12, 10**15]

sparse_rows = []
naive_base = None
iter_base = None

for b in b_sparse:
    if b <= 10**5:
        naive_time = measure(count_sp_naive, 2, b, 1)
        naive_kind = "measured"
        if b == 10**5:
            naive_base = naive_time
    else:
        naive_time = naive_base * b / 10**5
        naive_kind = "extrapolated"

    fastpow_time = measure(count_sp_fastpow, 2, b, 1)

    if b <= 10**7:
        iter_time = measure(count_sp_iter, 2, b, 1)
        iter_kind = "measured"
        if b == 10**7:
            iter_base = iter_time
    else:
        iter_time = iter_base * b / 10**7
        iter_kind = "extrapolated"

    sparse_rows.append((
        b,
        naive_time,
        naive_kind,
        fastpow_time,
        iter_time,
        iter_kind
    ))

    print(
        "b =", b,
        "| naive =", naive_time, naive_kind,
        "| fastpow =", fastpow_time,
        "| iter =", iter_time, iter_kind
    )

save_csv(
    "08_sparse_timing.csv",
    ["b", "naive_seconds", "naive_type", "fastpow_seconds", "iter_seconds", "iter_type"],
    sparse_rows
)

plt.figure(figsize=(9, 6))

plt.loglog(
    [row[0] for row in sparse_rows],
    [row[1] for row in sparse_rows],
    "o--",
    label="Sparse naive (measured + predicted)"
)

plt.loglog(
    [row[0] for row in sparse_rows],
    [row[3] for row in sparse_rows],
    "o-",
    label="Sparse fastpow (measured)"
)

plt.loglog(
    [row[0] for row in sparse_rows],
    [row[4] for row in sparse_rows],
    "o--",
    label="Sparse iter (measured + predicted)"
)

plt.xlabel("b")
plt.ylabel("Time (seconds)")
plt.title("Sparse model, k=500")
plt.legend()
save_plot("04_sparse_timing.png")


print("\nSPARSE CONDITION NUMBERS")

sparse_kappa_rows = []

for b in [10**6, 10**9, 10**12]:
    for a, c in [(2, 1), (3, 1), (2, 0)]:
        N = count_sp_fastpow(a, b, c)
        kappa = kappa_lab(a, b, c, count_sp_fastpow)
        sparse_kappa_rows.append((a, b, c, N, kappa))
        print(a, b, c, N, kappa)

save_csv(
    "09_sparse_kappa.csv",
    ["a", "b", "c", "N_sparse", "kappa_sparse"],
    sparse_kappa_rows
)


print("\nSPECIAL CASE: b=10^12, c=1")

b = 10**12

for a in [0, 1, 2, 3, b - 1]:
    print(a, count_sp_fastpow(a, b, 1))


print("\nALL EXPERIMENTS FINISHED")
print("Results saved in lab1_results/")
