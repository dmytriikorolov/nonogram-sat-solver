import random


def generate_grid(n: int, m: int):
    grid = []

    for i in range(n):
        row = [random.randint(0, 1) for j in range(m)]
        grid.append(row)

    return grid


def get_clues(line: list[int]):
    clues = []
    count = 0

    for cell in line:
        if cell == 1:
            count += 1
        elif count > 0:
            clues.append(count)
            count = 0

    if count > 0:
        clues.append(count)

    if not clues:
        return [0]

    return clues


def write_instance(grid, filename: str):
    n = len(grid)
    m = len(grid[0])

    with open(filename, "w") as f:
        f.write(f"{n} {m}\n")

        f.write("rows\n")
        for row in grid:
            clues = get_clues(row)
            f.write(" ".join(map(str, clues)) + "\n")

        f.write("columns\n")
        for j in range(m):
            column = [grid[i][j] for i in range(n)]
            clues = get_clues(column)
            f.write(" ".join(map(str, clues)) + "\n")


if __name__ == "__main__":
    random.seed(11)

    grid = generate_grid(40, 40)
    write_instance(grid, "tests/random40.txt")