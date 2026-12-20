import base64
import codecs

MORSE_DICT = {
    "A": ".-",
    "B": "-...",
    "C": "-.-.",
    "D": "-..",
    "E": ".",
    "F": "..-.",
    "G": "--.",
    "H": "....",
    "I": "..",
    "J": ".---",
    "K": "-.-",
    "L": ".-..",
    "M": "--",
    "N": "-.",
    "O": "---",
    "P": ".--.",
    "Q": "--.-",
    "R": ".-.",
    "S": "...",
    "T": "-",
    "U": "..-",
    "V": "...-",
    "W": ".--",
    "X": "-..-",
    "Y": "-.--",
    "Z": "--..",
    " ": "/",
    "1": ".----",
    "2": "..---",
    "3": "...--",
    "4": "....-",
    "5": ".....",
    "6": "-....",
    "7": "--...",
    "8": "---..",
    "9": "----.",
    "0": "-----",
}


def caesar_cipher(text, shift, decrypt=False):
    result = ""
    offset = -shift if decrypt else shift
    for char in text:
        if char.isascii() and char.isalpha():
            base = ord("A") if char.isupper() else ord("a")
            result += chr((ord(char) - base + offset) % 26 + base)
        else:
            result += char
    return result


def vigenere_cipher(text, key, decrypt=False):
    if not key or not (key.isascii() and key.isalpha()):
        raise ValueError("Keyword must contain only the letters A-Z")
    result = ""
    key = key.lower()
    key_index = 0
    for char in text:
        if char.isascii() and char.isalpha():
            shift = ord(key[key_index % len(key)]) - ord("a")
            if decrypt:
                shift = -shift
            base = ord("A") if char.isupper() else ord("a")
            result += chr((ord(char) - base + shift) % 26 + base)
            key_index += 1
        else:
            result += char
    return result


def rot13(text):
    return codecs.encode(text, "rot_13")


def base64_encode(text):
    return base64.b64encode(text.encode()).decode()


def base64_decode(text):
    try:
        return base64.b64decode(text.strip().encode(), validate=True).decode()
    except ValueError:
        raise ValueError("Input is not valid Base64 text") from None


def morse_encode(text):
    parts = []
    for char in text:
        code = MORSE_DICT.get(char.upper())
        if code is None:
            raise ValueError(f"Unsupported character: {char!r}")
        parts.append(code)
    return " ".join(parts)


def morse_decode(code):
    reverse_dict = {v: k for k, v in MORSE_DICT.items()}
    result = ""
    for symbol in code.split():
        char = reverse_dict.get(symbol)
        if char is None:
            raise ValueError(f"Unknown Morse sequence: {symbol!r}")
        result += char
    return result


def read_shift():
    try:
        return int(input("Enter shift value: "))
    except ValueError:
        raise ValueError("Shift must be a whole number") from None


def main():
    print("Welcome to the Encryption Tool!")
    print("1. Encrypt with Caesar")
    print("2. Decrypt with Caesar")
    print("3. Encrypt with Vigenère")
    print("4. Decrypt with Vigenère")
    print("5. Encode with ROT13")
    print("6. Encode with Base64")
    print("7. Decode Base64")
    print("8. Encode with Morse")
    print("9. Decode Morse")
    choice = input("Choose an option (1-9): ").strip()

    if choice not in {str(i) for i in range(1, 10)}:
        print("Invalid choice.")
        return

    text = input("Enter your message: ")

    try:
        if choice == "1":
            print("Encrypted:", caesar_cipher(text, read_shift()))
        elif choice == "2":
            print("Decrypted:", caesar_cipher(text, read_shift(), decrypt=True))
        elif choice == "3":
            key = input("Enter keyword: ")
            print("Encrypted:", vigenere_cipher(text, key))
        elif choice == "4":
            key = input("Enter keyword: ")
            print("Decrypted:", vigenere_cipher(text, key, decrypt=True))
        elif choice == "5":
            print("ROT13:", rot13(text))
        elif choice == "6":
            print("Base64 Encoded:", base64_encode(text))
        elif choice == "7":
            print("Base64 Decoded:", base64_decode(text))
        elif choice == "8":
            print("Morse Encoded:", morse_encode(text))
        elif choice == "9":
            print("Morse Decoded:", morse_decode(text))
    except ValueError as e:
        print("Error:", e)


if __name__ == "__main__":
    main()
