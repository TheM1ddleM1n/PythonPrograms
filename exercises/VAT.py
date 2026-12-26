from decimal import ROUND_HALF_UP, Decimal

VAT_RATE = Decimal("0.20")
CENT = Decimal("0.01")


def vat(total):
    return (total * VAT_RATE).quantize(CENT, rounding=ROUND_HALF_UP)


def main():
    total = Decimal("100.12")
    value_added_tax = vat(total)
    to_pay = total + value_added_tax
    print(f"Total £{total:.2f} VAT £{value_added_tax:.2f} To pay £{to_pay:.2f}")


if __name__ == "__main__":
    main()
