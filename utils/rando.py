from datetime import date, timedelta

def main():
    walker = date(year=2026, month=1, day=1)
    initial_year = walker.year

    running_total: float = 0

    while walker.year < initial_year + 1:
        running_total += walker.month + (walker.day / 100)
        print(f"{walker.month + (walker.day / 100):.2f}")
        walker += timedelta(days=1)

    print(f"Running total for {initial_year}: {running_total}")


if __name__ == "__main__":
    main()
