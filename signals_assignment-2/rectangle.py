"""
Custom Classes in Python - Rectangle

Requirements satisfied:
  1. __init__ requires length: int and width: int.
  2. Instances are iterable (Rectangle implements __iter__).
  3. Iteration yields, in order:
       {'length': <VALUE_OF_LENGTH>}
       {'width':  <VALUE_OF_WIDTH>}

Run with:  python rectangle.py
"""


class Rectangle:
    def __init__(self, length: int, width: int):
        if not isinstance(length, int) or not isinstance(width, int):
            raise TypeError("length and width must both be int")
        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}


if __name__ == "__main__":
    rect = Rectangle(10, 5)

    print("Iterating with a for loop:")
    for item in rect:
        print(item)

    print("\nAs a list:", list(Rectangle(7, 3)))
