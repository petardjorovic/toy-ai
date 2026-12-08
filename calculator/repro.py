from pkg.calculator import Calculator

calc = Calculator()

cases = [
    ("3 + 7 * 2", 17),
    ("3 * 4 + 5", 17),
    ("2 * 3 - 8 / 2 + 5", 7),
    ("3 + 5", 8),
    ("10 - 4", 6),
    ("3 * 4", 12),
    ("10 / 2", 5),
    ("10 - 4 + 5", 11),
    ("10 + 4 - 5", 9),
    ("100 / 10 * 2", 20),
]

failures = 0
for expr, expected in cases:
    result = calc.evaluate(expr)
    ok = result == expected
    if not ok:
        failures += 1
    print(f"{'PASS' if ok else 'FAIL'}: {expr!r} = {result} (expected {expected})")

print()
print("Bug reproduced!" if failures else "All cases pass.")
