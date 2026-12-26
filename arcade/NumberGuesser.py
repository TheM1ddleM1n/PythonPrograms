import random
import sys
import time

RANGES = {"1": 50, "2": 100, "3": 500, "4": 1500, "5": 2000, "X": 1000}


def slow(text, delay=0.03):
    for c in text:
        sys.stdout.write(c)
        sys.stdout.flush()
        time.sleep(delay)
    print()


def intro():
    slow("Welcome to NumberGuesser 1.0 !", 0.05)
    print()
    time.sleep(0.5)


def choose_mode():
    while True:
        slow("Choose difficulty:")
        slow("1 = Easy")
        slow("2 = Normal")
        slow("3 = Hard")
        slow("4 = Very Hard")
        slow("5 = Extreme")

        mode = input().strip().upper()

        if mode == "404":
            return "X"

        if mode in ("1", "2", "3", "4", "5"):
            return mode

        slow("Please choose a number from 1 to 5")


def play(mode):
    limit = RANGES[mode]
    number = random.randint(1, limit)
    attempts = 0

    slow(f"Guess a number between 1 and {limit}")

    while True:
        try:
            guess = int(input().strip())
        except ValueError:
            slow("Please enter a whole number")
            continue

        attempts += 1

        if guess > number:
            slow("Lower")
        elif guess < number:
            slow("Higher")
        else:
            slow("You won in " + str(attempts) + " attempts")
            break


def secret_reveal():
    slow("Secret mode unlocked")
    time.sleep(0.5)
    slow("Range increased")
    time.sleep(0.5)
    slow("Good luck")


def main():
    while True:
        intro()

        mode = choose_mode()

        if mode == "X":
            secret_reveal()

        play(mode)

        slow("Play again? (y/n)")

        if input().strip().lower() != "y":
            break

    input("Press Enter to exit...")


if __name__ == "__main__":
    main()
