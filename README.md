# Nonogram SAT Solver



## 1. Problem Description

A **Nonogram** is a logic puzzle played on a rectangular grid. 
The goal is to determine which cells should be filled and which will remain empty based on numerical 
*clues* given in the input for every row and column. 
*clue* is given as an array of numbers, each entry describes the number of consecutive cells to be filled.

For example, a row with 8 cells and clues`[3, 2]` can look like this: 

```text
FFFEFFEE
```
In this example F is filled cell and E is empty.
TODO: make the filled and empty cells as nice colours in CLI.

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

At the same sime, if the problem is unsatisfiable -- the program reports it.

Note that invalid input is reported and treated  separately. 


#TODO: colored output instead of F and E

## SAT Encoding

## SAT Encoding

### Motivation

At first I thought about generating every possible valid patern for every row and column, but
obviously its very bad choice because the number of such valid patters is exponential.
So, based on my real-life solving of this problem I decided to implement the patters by bocks.

### Boolean Variables
There are three types of Boolean variables:
- x_(i,j): represents whether the cell at row `i` and column `j` is filled
- r_(i,k,p): represents whether the k-th block of row `i` starts at position `p`
- c_(j,k,p): represents whether the `k`-th block of column `j` starts at position `p`

Since there are `nm` cells, all new boolean variables will start from ID nm+1
### Constraints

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
between two blocks.

If block `k` starts at position `p` and has length `a_k`, its last occupied position is `p+a_k-1`.

Because next cell must be empty => next clock can start no earlier than:

`q >= p+a_k+1`

So, for every pair of starting positions which satisfy:

`q<p+a_k+1`

we have this constraint:
NOT (s_(k,p) AND s_(k+1,q)) 

which gives us the CNF clause:
NOT s_(k,p) OR NOT s_(k+1,q)

This is to ensure that blocks are in correct order and dont overlap
#### 4. Empty clues

If a clue is given as `[0]`, all cells in the corresponding line must be empty.

For every cell variable `x_i` in the line, we introduce a unit clause:

`not x_i`

## Benchmarking

TODO

## References

- [Nonogram — Wikipedia](https://en.wikipedia.org/wiki/Nonogram)
