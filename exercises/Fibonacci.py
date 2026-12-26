def read_terms():
    while True:
        try:
            return int(input("How many terms in this sequence? "))
        except ValueError:
            print("Please enter a whole number")


def main():
    nterms = read_terms()
    if nterms <= 0:
        print("Please enter a positive integer")
        return

    a, b = 0, 1
    print("Fibonacci sequence:")
    for _ in range(nterms):
        print(a)
        a, b = b, a + b


if __name__ == "__main__":
    main()
