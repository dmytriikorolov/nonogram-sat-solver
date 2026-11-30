# Nonogram SAT Solver



## Problem Description

A **Nonogram** is a logic puzzle played on a rectangular grid. 
The goal is to determine which cells should be filled and which will remain empty based on numerical 
*clues* given in the input for every row and column. 
*clue* is given as an array of numbers, each entry describes the number of consecutive cells to be filled.

For example, a row with 8 cells and clues`[3, 2]` can look like this: 

```text
FFFEFFEE
```
In this example F is filled cell and E is empty.

A solution is valid if all row and column clues are satisfied simultaneously.

## I/O 
### Input

I decided to go with simple .txt file format, the input will have the following form:

- First line is given as two integers `n` and `m` separated by 1 space – number of rows and columns respectively
- Those numbers represented both the dimensions of puzzle + number of clues in each section (rows, columns)
- Then, each clue is given as an array of integers separated by space 
- If a clue has 0 – it means that the row is empty
- Blank lines are reported

Example:
```text
3 3
rows
1 1
3
1 1
columns
3
1
3
```

### Output
If all clues can be satisfied – the program will display a valid solution

For our example input it will be:

```text
FEF
FFF
FEF
```
Once again, in this example F is filled cell and E is empty.

At the same time, if the problem is unsatisfiable -- the program reports it.

Note that invalid input is reported and treated separately. 



### User Documentation

To run the program ensure that Python3 and Glucose 4.2 are installed. Nothing else is needed

Basic usage:

`python3 nonogram.py`

By default, the program solves tests/wikipedia.txt.

### Command-line arguments

1) Argument: -i, --input. Description: Path to input file. Default: tests/wikipedia.txt
2) Argument: -o, --output. Description: Path to the generated dimacs cnf file. Default: out.cnf
3) Arguments: -s, --solver. Description: Path to the Glucose exe. Default: ./glucose 
4) Arguments: -v, --verbose. Description: Display full Glucose output. Default: false
5) Argument: --dump-cnf. Description: Print the generated cnf formula. Default: false
6) Arguments: -h, --help. Description: Display all available arguments. 

For example, to solve the hard instance and see the full output of the solver:

`python3 nonogram.py -i tests/random40.txt -v`

To see the generated CNF formula for a small instance:

`python3 nonogram.py -i tests/test1.txt --dump-cnf`

The program also prints the number of variables, number of clauses and time spent by CPU

If the problem is satisfiable, the solution is displayed using black and white cells. Black = filled cell, 
White = empty cell.

## SAT Encoding

## Motivation

At first, I thought about generating every possible valid patern for every row and column, but
obviously its very bad choice because the number of such valid patterns is exponential.
So, based on my real-life solving of this problem I decided to implement the patters by blocks.

## Boolean Variables
There are three types of Boolean variables:
- x_(i,j): represents whether the cell at row `i` and column `j` is filled
- r_(i,k,p): represents whether the `k`-th block of row `i` starts at position `p`
- c_(j,k,p): represents whether the `k`-th block of column `j` starts at position `p`

Since there are `nm` cells, all new boolean variables will start from ID nm+1
## Constraints

I used some basic mathematics to derive some constraints, so I will introduce some notation. Also note 
that from perspective of puzzle row and column are the same thing.

- `L`: length of the line
- `a_k`: length of the k-th block
- `s_(k,p)`: Boolean variable showing if block `k` starts at pos `p`

For each block, its possible starting positions are:

0 <=  p <= L-a_k

#### 1. At least one starting position
It will be disjunction of blocks.

This is already 1 CNF clause.

#### 2. At most one starting position

A block cannot start at two different positions simultaneously.

For any two distinct starting positions $p$ and $q$:
NOT (s_(k,p) AND s_(k,q))  ~ NOT s_(k,p) OR NOT s_(k,q)
Constraints 1 and 2 ensure that every block has exactly 1 position.

#### 3. Block ordering and separation

Blocks must appear in the order specified by the clues. And also, there must be at least 1 empty space
between two blocks. (Exception is last block)

If block `k` starts at position `p` and has length `a_k`, its last occupied position is `p+a_k-1`.

Because next cell must be empty => next block can start no earlier than:

`q >= p+a_k+1`

So, for every pair of starting positions which satisfy:

`q<p+a_k+1`

we have this constraint:
`NOT (s_(k,p) AND s_(k+1,q))` 

which gives us the CNF clause:
`NOT s_(k,p) OR NOT s_(k+1,q)`

This is to ensure that blocks are in correct order and dont overlap
#### 4. Empty clues

If a clue is given as `[0]`, all cells in the corresponding line must be empty.

For every cell variable `x_i` in the line, we introduce a unit clause:

`not x_i`

#### 5. Block implies filled cells

If block `k` starts at pos `p` and has length `a_k`, all cells from pos `p` to `p+a_k-1` must be filled

So, for every cell at position t which satisfies:

`p <= t < p+a_k`

we have this constraint:

`s_(k,p) -> x_t`

which gives us the CNF clause:

`NOT s_(k,p) OR x_t`


#### 6. Filled cell implies block

The previous constraint makes sures that all cells covered by a block are filled, 
but it does not prevent other cells from being filled

So, for every cell at pos `t`, we have to find all possible starting positions of all blocks that can cover this cell
A block `k` starting at pos `p` can cover cell `t` if:

`p <= t < p+a_k`

if `s_1, s_2, ..., s_l` are the vars representing all such possible block placements

If cell t is filled, at least one of these variables must be true:

`x_t -> (s_1 OR s_2 OR ... OR s_l)`

which gives us the CNF clause:

`NOT x_t OR s_1 OR s_2 OR ... OR s_l`

Together, constraints 5 and 6 ensure that a cell is filled if and only if its is covered by a block

## Benchmarking

For benchmarking I decided to go with several tests: 
1) test1.txt contains a very small, human solvable nonogram puzzle
2) unsat.txt contains a very small, human verifiable puzzle that can't be solved 
3) since I started researching about the project from wikipedia I used its logo for wikipedia.txt 
as one nice puzzle that human cant solve quickly, but program can solve it very quickly
4) I created a random40.txt with fixed seed that takes about 29 seconds for program to be solved (see other parts
of documentation)

I am running MacBook Air M2 with 8 gb ram. 
Here are the runtime results for all the tests:

### test1.txt:
CPU time: 0.001091 s

### wikipedia.txt
CPU time: 0.042758 s

### random40.txt 
CPU time: 28.9444 s

## Random instance generation

I created a simple python file that generates more or less hard instance to solve for computer.
The idea is very simple: first we generate a random matrix NxM, every cell has a probability 0.5 of being filled

Then, for every row and column I calculate the lengths of consecutive blocks of filled cells and 
write them as a clue.

Obviously, this instance is satisfiable 


To generate the instance, run:

`python3 generate_hard.py`

## References

- [Nonogram — Wikipedia](https://en.wikipedia.org/wiki/Nonogram)
