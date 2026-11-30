import subprocess
import argparse
class Nonogram:
    def __init__(self, filename: str):
        self.filename = filename
        self.n = 0
        self.m = 0

        self.row_clues = []
        self.col_clues = []

    def _read_clues(self, input, count: int, length: int):
        result = []

        for i in range(count):
            line = input.readline().strip()

            if not line:
                raise ValueError("Empty lines are not allowed")

            clues = list(map(int, line.split()))
            self._validate_clue(clues, length)
            result.append(clues)

        return result


    def parse_input(self):
        with open(self.filename, "r") as input:
            self.n, self.m = map(int, input.readline().split())

            # validation
            if self.n <= 0 or self.m <= 0:
                raise ValueError("Wrong format of dimensions, numbers must be positive")

            # reading rows header
            if input.readline().strip() != "rows":
                raise ValueError("Expected rows header")

            self.row_clues = self._read_clues(input, self.n, self.m)

            # now the same for columns
            if input.readline().strip() != "columns":
                raise ValueError("Expected columns header")

            self.col_clues = self._read_clues(input, self.m, self.n)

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



    def encode(self):
        # encode all rows
        for i in range(self.puzzle.n):
            cells = [self._cell_id(i, j) for j in range(self.puzzle.m)]
            self._encode_line(cells, self.puzzle.row_clues[i])

        # encode all columns
        for j in range(self.puzzle.m):
            cells = [self._cell_id(i, j) for i in range(self.puzzle.n)]
            self._encode_line(cells, self.puzzle.col_clues[j])

    def to_dimacs(self, filename: str):
        with open(filename, "w") as f:
            f.write(f"p cnf {self.num_variables} {len(self.clauses)}\n")

            for clause in self.clauses:
                f.write(" ".join(map(str, clause)) + " 0\n")

    def run_solver(self, cnf_file: str, solver_path: str, verbose: bool = False):
        try:
            res = subprocess.run([solver_path, cnf_file, "-model"], capture_output=True, text=True)
        except FileNotFoundError:
            raise RuntimeError(f"solver not found: {solver_path}")

        raw = res.stdout

        if verbose:
            print(raw)


        model = []
        is_sat = None


        for line in raw.splitlines():
            if line == "s SATISFIABLE":
                is_sat = True

            elif line == "s UNSATISFIABLE":
                is_sat = False

            elif line.startswith("c CPU time"):
                print("CPU time:", line.split(":")[1].strip())

            elif line.startswith("v "):
                for p in line.split()[1:]:
                    val = int(p)

                    if 0 < abs(val) <= self.puzzle.n * self.puzzle.m:
                        model.append(val)

        if is_sat is None:
            raise RuntimeError("Unknown result")

        return is_sat, model

    def decode(self, model: list[int]):
        BLACK = "\033[40m  \033[0m"
        WHITE = "\033[47m  \033[0m"

        filled = set(val for val in model if val > 0)

        for i in range(self.puzzle.n):
            row = ""

            for j in range(self.puzzle.m):
                if self._cell_id(i, j) in filled:
                    row += BLACK
                else:
                    row += WHITE

            print(row)






if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("-i", "--input", default="tests/wikipedia.txt", help="Path to input file")

    parser.add_argument("-o", "--output", default="out.cnf", help="Path to DIMACS output file")

    parser.add_argument("-s", "--solver", default="./glucose", help="Path to SAT solver")

    parser.add_argument("-v", "--verbose", action="store_true", help="Display full solver output")

    parser.add_argument("--dump-cnf", action="store_true", help="Print the DIMACS CNF formula")
    args = parser.parse_args()

    try:
        puzzle = Nonogram(args.input)
        puzzle.parse_input()

        encoder = NonogramSAT(puzzle)
        encoder.encode()

        print(f"vars: {encoder.num_variables}")
        print(f"clauses: {len(encoder.clauses)}")

        encoder.to_dimacs(args.output)
        if args.dump_cnf:
            with open(args.output, "r") as f:
                print(f.read())


        sat, model = encoder.run_solver(args.output, args.solver, args.verbose)

        if sat:
            print("SATISFIABLE")
            encoder.decode(model)
        else:
            print("UNSATISFIABLE")

    except ValueError as e:
        print(f"Invalid input: {e}")


    except RuntimeError as e:
        print(f"Solver error: {e}")