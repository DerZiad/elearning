"""Small random helpers shared by the exercise modules."""
from random import choice


def random_position(size=3):
    """Index where the right answer is inserted among the wrong choices."""
    return choice(range(size))


def pick(sequence):
    """Random element of a sequence (IndexError when it is empty)."""
    return choice(sequence)


def confirmation_code():
    """Five random numbers between 0 and 19 glued together, e.g. '7120315'."""
    return "".join(str(choice(range(20))) for _ in range(5))
