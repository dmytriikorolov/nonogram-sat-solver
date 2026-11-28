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


class NonogramSAT:
    def __init__(self, puzzle: Nonogram):
        self.puzzle = puzzle
        self.clauses: list[list[int]] = []
        self.num_variables = puzzle.n * puzzle.m

    # common way to represent 2d coord as 1 number
    def _cell_id(self, i: int, j: int):
        return i * self.puzzle.m + j + 1


    # this is needed for creating new vars id
    def _new_variable(self):
        self.num_variables += 1
        return self.num_variables

    def _encode_line(self, cells: list[int], clues: list[int]):

        length = len(cells)
        if clues == [0]:
            for cell in cells:
                self.clauses.append([-cell]) # not cell


            return


        # here comes my suggested implementation: we use consectutive blocks


        # we will create vars for every possible block starting position
        block_starts = []

        for block_len in clues:
            starts = {}

            for p in range(length - block_len + 1):
                starts[p] = self._new_variable()

            block_starts.append(starts)

        # every block must have at least 1 starting pos
        for starts in block_starts:
            self.clauses.append(list(starts.values()))

        # every block must have at most 1 starting pos
        for starts in block_starts:
            variables = list(starts.values())

            for i in range(len(variables)):
                for j in range(i + 1, len(variables)):
                    self.clauses.append([-variables[i], -variables[j]])



        # every block must be in correct order 1 > 2 > 3 ...
        # each block expect the last one occupies its length + 1 empty cell
        for k in range(len(clues) - 1):
            for p, var1 in block_starts[k].items():
                for q, var2 in block_starts[k + 1].items():
                    if q < p + clues[k] + 1:
                        self.clauses.append([-var1, -var2])


        # s_(k,1) -> (x1 and x2 and x3) ~ not s_(k,p) or x_t
        # if a block starts at position p, all cells it occupies must be filled
        for k in range(len(clues)):
            for p, var in block_starts[k].items():
                for t in range(p, p + clues[k]):
                    self.clauses.append([-var, cells[t]])




        # every filled cell must belong to at least one block
        for t in range(length):
            covering_blocks = []

            for k in range(len(clues)):
                for p, var in block_starts[k].items():
                    if p <= t < p + clues[k]:
                        covering_blocks.append(var)

            self.clauses.append([-cells[t]] + covering_blocks)






if __name__ == "__main__":
    try:
        puzzle = Nonogram("tests/test1.txt")
        puzzle.parse_input()

        encoder = NonogramSAT(puzzle)
        encoder._encode_line([4, 5, 6], [1, 1])

        print(encoder.clauses)
        print(encoder.num_variables)



    except ValueError as e:
        print(f"Invalid input: {e}")