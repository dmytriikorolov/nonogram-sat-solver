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

TODO

## Benchmarking

TODO

## References

- [Nonogram — Wikipedia](https://en.wikipedia.org/wiki/Nonogram)
