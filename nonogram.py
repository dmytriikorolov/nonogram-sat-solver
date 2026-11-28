class Nonogram:
    def __init__(self, filename: str):
        self.filename = filename
        self.n = 0
        self.m = 0

        self.row_clues = []
        self.col_clues = []

    def parse_input(self):
        with open(self.filename, "r") as input:
            self.n, self.m = map(int, input.readline().split())

            # validation
            if self.n <= 0 or self.m <= 0:
                raise ValueError("Wrong format of dimensions, numbers must be positive")

            # reading rows header
            if input.readline().strip() != "rows":
                raise ValueError("Expected rows header")

            for i in range(self.n):
                line = input.readline().strip()

                if not line:
                    raise ValueError("Empty lines are not allowed")

                clues = list(map(int, line.split()))
                # we dont need to validate that the int is actually int thanks to python it raises ValueError if it sees
                # something like 'abc' instead of 5

                self._validate_clue(clues, self.m)
                self.row_clues.append(clues)

            # now the same for columns
            if input.readline().strip() != "columns":
                raise ValueError("Expected columns header")

            for i in range(self.m):
                line = input.readline().strip()

                if not line:
                    raise ValueError("Empty lines are not allowed")

                clues = list(map(int, line.split()))

                self._validate_clue(clues, self.n)
                self.col_clues.append(clues)

            # check that there is nothing left
            for line in input:
                raise ValueError("Extra input is not allowed")

    def _validate_clue(self, clue: list[int], length: int):
        if not clue:
            raise ValueError("Clue cannot be empty")

        if clue == [0]:
            return

        if any(value <= 0 for value in clue):
            raise ValueError("Clue value must be > 0")

        if sum(clue) + len(clue) - 1 > length:
            raise ValueError("Clues take too much space")





if __name__ == "__main__":
    for i in range(1, 6):
        print(f"\ntest number: {i}:")

        try:
            puzzle = Nonogram(f"tests/test{i}.txt")
            puzzle.parse_input()
            print("OK")
            print(puzzle.row_clues)
            print(puzzle.col_clues)

        except ValueError as e:
            print(f"Invalid input: {e}")