import os
import random
import sys


def clear():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


DIFFICULTIES = {1: 1000, 2: 1500, 3: 2000}

try:
    choice = int(input("Choose a difficulty between 1 and 3: "))
    clear()
except ValueError:
    print("Invalid Choice")
    input()
    sys.exit()

max_number = DIFFICULTIES.get(choice)
if max_number is None:
    print("Invalid Choice")
    input()
    sys.exit()

secret = random.randint(1, max_number)

print("In this program you will need to guess the number I am thinking of")
print(f"I am thinking of a number between 1 and {max_number}")

while True:
    try:
        guess = int(input())
        if guess < secret:
            print("Your guess is too low! Please try again.")
        elif guess > secret:
            print("Your guess is too high! Please try again.")
        else:
            print("Well done!! Your guess is correct!")
            input()
            break
    except ValueError:
        print("Please enter a valid number.")
