import re


def clean(name):
    return re.sub(r"[^a-z]", "", name)


def main():
    print("Username Generator\n" + "-" * 20)

    try:
        first = input("First name: ").strip().lower()
        last = input("Surname: ").strip().lower()
        year = input("Year of birth (YYYY): ").strip()

        if not (
            re.fullmatch(r"[a-z\s\-']+", first)
            and re.fullmatch(r"[a-z\s\-']+", last)
            and re.fullmatch(r"\d{4}", year)
        ):
            raise ValueError(
                "Invalid format. Use letters for names and 4 digits for year."
            )

        first = clean(first)
        last = clean(last)
        if not first or not last:
            raise ValueError("Names must contain at least one letter.")

        username = f"{last[:4]}{first[0]}{year[1:]}"

        print(f"\nYour username: {username}")

    except ValueError as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
