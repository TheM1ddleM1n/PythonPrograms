def find(phrase, word):
    start = phrase.find(word)
    if start == -1:
        return None
    return start, start + len(word) - 1


def main():
    phrase = "Clean code always looks like it was written by someone who cares."
    word = "written"
    result = find(phrase, word)
    if result is None:
        print("'{}' was not found in '{}'.".format(word, phrase))
        return
    start, end = result
    print(
        "'{}' can be found between characters {} and {} in '{}'.".format(
            word, start, end, phrase
        )
    )


if __name__ == "__main__":
    main()
