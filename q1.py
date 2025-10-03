"""
sudoku_solver.py

Implement the function `solve_sudoku(grid: List[List[int]]) -> List[List[int]]` using a SAT solver from PySAT.
"""

from pysat.formula import CNF
from pysat.solvers import Solver
from typing import List

def solve_sudoku(grid: List[List[int]]) -> List[List[int]]:
    """Solves a Sudoku puzzle using a SAT solver. Input is a 2D grid with 0s for blanks."""

    # TODO: implement encoding and solving using PySAT
    cnf = CNF()

    # Initial Grid Encoding
    col_len=len(grid[0])
    initial_config=[]
    for i in range(col_len) :
        for j in range(col_len) :
            if(grid[i][j]!=0) :
                initial_config.append(((i*9)+j+1)+(81*(grid[i][j]-1)))
    cnf.append(initial_config)
     
    #each number is there in each row
    for k in range(0,9) :
        for j in range(0,9) :
            row=[]
            for i in range(1+(9*j)+(81*k),10+(9*j)+(81*k)) :
                row.append(i)
            cnf.append(row)
    
    #each number is there in each column
    for k in range(0,9) :
        for i in range(1,10) :
            row=[]
            for j in range(0,9) :
                row.append(i+(9*j)+(81*k))
            cnf.append(row)

    #each number is in each grid
    row=[]
    for l in range(0,9) :
        large_grid=[]
        for k in range(0,9) :
            row_start=((k%3)*3)
            col_start=(k//3)*3
            small_grid=[]
            for i in range(0,3):
                for j in range(0,3) :
                    small_grid.append((i+col_start)*9+1+j+row_start+(81*l))
            cnf.append(small_grid)

    #each cell contains only one number
    row=[]
    for k in range(1,82) :
        for a in range(0,9) :
            for b in range(a+1,9) :
                cnf.append([-(k+81*a),-(k+81*b)])

    with Solver(name='glucose3') as solver:
        solver.append_formula(cnf.clauses)
        solver.solve()
        model = solver.get_model()

        for i in range(0,729) :
            if(model[i]>0) :
                rem=i%81
                grid[rem//9][rem%9]=((i//81)+1)
    return grid
        