"""
Sokoban Solver using SAT (Boilerplate)
--------------------------------------
Instructions:
- Implement encoding of Sokoban into CNF.
- Use PySAT to solve the CNF and extract moves.
- Ensure constraints for player movement, box pushes, and goal conditions.

Grid Encoding:
- 'P' = Player
- 'B' = Box
- 'G' = Goal
- '#' = Wall
- '.' = Empty space
"""

from pysat.formula import CNF
from pysat.solvers import Solver

# Directions for movement
DIRS = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}


class SokobanEncoder:
    def __init__(self, grid, T):
        """
        Initialize encoder with grid and time limit.

        Args:
            grid (list[list[str]]): Sokoban grid.
            T (int): Max number of steps allowed.
        """
        self.grid = grid
        self.T = T
        self.N = len(grid)
        self.M = len(grid[0])

        self.goals = []
        self.boxes = []
        self.player_start = None

        # TODO: Parse grid to fill self.goals, self.boxes, self.player_start
        self._parse_grid()

        self.num_boxes = len(self.boxes)
        self.cnf = CNF()

    def _parse_grid(self):
        """Parse grid to find player, boxes, and goals."""
        # TODO: Implement parsing logic
        for i in range(0,self.N) :
            for j in range(0,self.M) :
                if self.grid[i][j]=='P' :
                    self.player_start=(i,j)
                elif self.grid[i][j]=='B' :
                    self.boxes.append((i,j))
                elif self.grid[i][j]=='G' :
                    self.goals.append((i,j))

    # ---------------- Variable Encoding ----------------
    def var_player(self, x, y, t):
        """
        Variable ID for player at (x, y) at time t.
        """
        # TODO: Implement encoding scheme
        return ((((t*(self.num_boxes+1)) + self.num_boxes)* self.M * self.N) + (x * self.M) + y + 1)


    def var_box(self, b, x, y, t):
        """
        Variable ID for box b at (x, y) at time t.
        """
        # TODO: Implement encoding scheme
        return ((((t*(self.num_boxes+1)) + b)* self.M * self.N )+ (x * self.M )+ y + 1)
    
    def isvalid(self,i,j) :
        return (i>=0 and i<=self.N-1 and j>=0 and j<=self.M-1 and self.grid[i][j]!='#')

    # ---------------- Encoding Logic ----------------
    def encode(self):
        """
        Build CNF constraints for Sokoban:
        - Initial state
        - Valid moves (player + box pushes)
        - Non-overlapping boxes
        - Goal condition at final timestep
        """
        # TODO: Add constraints for:
        # 1. Initial conditions
        # 2. Player movement
        # 3. Box movement (push rules)
        # 4. Non-overlap constraints
        # 5. Goal conditions
        # 6. Other conditions
        
        # Initial Condition: Player starts at initial defined position at t=0
        x,y=self.player_start
        self.cnf.append([self.var_player(x,y,0)])

        # Initial Condition: Each box startsat initial defined position at t=0
        cnt=0
        for b in self.boxes:
            x,y=b
            self.cnf.append([self.var_box(cnt,x,y,0)])
            cnt+=1

        # Goal Condition: Each box should be on a goal at time t=T 
        for x,y in self.goals:
            row=[]
            for k in range(0, self.num_boxes):
                row.append(self.var_box(k,x, y,self.T))
            self.cnf.append(row)

        # Each box must be at atleast one position at any time
        for t in range(self.T+1):
            for b in range(self.num_boxes):
                row=[]
                for i in range(self.N):
                    for j in range(self.M):
                        if self.isvalid(i,j):
                            row.append(self.var_box(b,i,j,t))
                if row: self.cnf.append(row)

        # Player must be at atleast one position at any time
        for t in range(self.T+1):
            row=[]
            for i in range(self.N):
                for j in range(self.M):
                    if self.isvalid(i,j):
                        row.append(self.var_player(i,j,t))
            if row: self.cnf.append(row)
                
        # One box cannot be at two positions at same time
        for t in range(self.T+1) :
            for b in range(self.num_boxes) :
                for i1 in range(self.N):
                    for j1 in range(self.M):
                        for i2 in range(self.N):
                            for j2 in range(self.M):
                                if (i1,j1)!=(i2,j2) :
                                    if(self.isvalid(i1,j1) and self.isvalid(i2,j2)) :
                                            self.cnf.append([-self.var_box(b, i1, j1, t), -self.var_box(b, i2, j2, t)])

        # Player cannot be at two positions at same time
        for t in range(self.T+1) :
            for i1 in range(self.N):
                for j1 in range(self.M):
                    for i2 in range(self.N):
                        for j2 in range(self.M):
                            if (i1,j1)!=(i2,j2) :
                                if(self.isvalid(i1,j1) and self.isvalid(i2,j2)) :
                                    self.cnf.append([-self.var_player(i1,j1,t), -self.var_player(i2,j2,t)])

        # No two boxes can be at same cell at same time
        for t in range(self.T+1) :
            for i in range(self.N):
                    for j in range(self.M):
                        if self.isvalid(i,j):
                            for b1 in range(self.num_boxes):
                                for b2 in range(b1+1,self.num_boxes):
                                    self.cnf.append([-self.var_box(b1,i,j,t), -self.var_box(b2,i,j,t)])

        # Player and box cannot be at same position at same time 
        for t in range(self.T+1) :
            for i in range(self.N):
                    for j in range(self.M):
                        if self.isvalid(i,j):
                            for b in range(self.num_boxes):
                                    self.cnf.append([-self.var_box(b,i,j,t), -self.var_player(i,j,t)])

        # If the player is at a cell at time t then it can be either on the same cell or any of the four adjacent cells at time t+1 
        for t in range(self.T) :
            for i in range(self.N):
                for j in range(self.M) :
                    if not self.isvalid(i,j) : continue
                    row=[]
                    row.append(-1*self.var_player(i,j,t+1))
                    row.append(self.var_player(i,j,t))
                    if self.isvalid(i-1,j) :
                        row.append(self.var_player(i-1,j,t))
                    if self.isvalid(i,j-1) :
                        row.append(self.var_player(i,j-1,t))
                    if self.isvalid(i+1,j) :
                        row.append(self.var_player(i+1,j,t))
                    if self.isvalid(i,j+1) :
                        row.append(self.var_player(i,j+1,t))
                    self.cnf.append(row)

        # If the box is at a cell at time t then it can be either on the same cell or any of the four adjacent cells at time t+1 if another adjacent cell is valid
        for t in range(self.T) :
            for i in range(self.N):
                for j in range(self.M) :
                    for b in range(self.num_boxes) :
                        if not self.isvalid(i,j) : continue
                        row=[]
                        row.append(-1*self.var_box(b,i,j,t+1))
                        row.append(self.var_box(b,i,j,t))
                        if self.isvalid(i-1,j) and self.isvalid(i-2,j) :
                            row.append(self.var_box(b,i-1,j,t))
                        if self.isvalid(i,j-1) and self.isvalid(i,j-2) :
                            row.append(self.var_box(b,i,j-1,t))
                        if self.isvalid(i+1,j) and self.isvalid(i+2,j) :
                            row.append(self.var_box(b,i+1,j,t))
                        if self.isvalid(i,j+1) and self.isvalid(i,j+2) :
                            row.append(self.var_box(b,i,j+1,t))
                        self.cnf.append(row)

        # If a box is at a cell at time t and the player is on an adjacent cell and then the player moves to the cell on the box 
        # then the box may be pushed forward by the player if the cell in the front of the box is valid
        for t in range(0,self.T) :
            for i in range(0,self.N) :
                for j in range(0,self.M) :
                    if not self.isvalid(i,j) : continue
                    for b in range(0,self.num_boxes) :
                        if(self.isvalid(i,j+1) and self.isvalid(i,j+2)) :
                            self.cnf.append([-self.var_player(i,j,t),-self.var_box(b,i,j+1,t),-self.var_player(i,j+1,t+1),self.var_box(b,i,j+2,t+1)])

                            self.cnf.append([-self.var_box(b,i,j+1,t),-self.var_box(b,i,j+2,t+1),self.var_player(i,j,t)])
                            self.cnf.append([-self.var_box(b,i,j+1,t),-self.var_box(b,i,j+2,t+1),self.var_player(i,j+1,t+1)])

                        if(self.isvalid(i,j-1) and self.isvalid(i,j-2)) :
                            self.cnf.append([-self.var_player(i,j,t),-self.var_box(b,i,j-1,t),-self.var_player(i,j-1,t+1),self.var_box(b,i,j-2,t+1)])

                            self.cnf.append([-self.var_box(b,i,j-1,t),-self.var_box(b,i,j-2,t+1),self.var_player(i,j,t)])
                            self.cnf.append([-self.var_box(b,i,j-1,t),-self.var_box(b,i,j-2,t+1),self.var_player(i,j-1,t+1)])

                        if(self.isvalid(i+1,j) and self.isvalid(i+2,j)) :
                            self.cnf.append([-self.var_player(i,j,t),-self.var_box(b,i+1,j,t),-self.var_player(i+1,j,t+1),self.var_box(b,i+2,j,t+1)])

                            self.cnf.append([-self.var_box(b,i+1,j,t),-self.var_box(b,i+2,j,t+1),self.var_player(i,j,t)])
                            self.cnf.append([-self.var_box(b,i+1,j,t),-self.var_box(b,i+2,j,t+1),self.var_player(i+1,j,t+1)])

                        if(self.isvalid(i-1,j) and self.isvalid(i-2,j)) :
                            self.cnf.append([-self.var_player(i,j,t),-self.var_box(b,i-1,j,t),-self.var_player(i-1,j,t+1),self.var_box(b,i-2,j,t+1)])

                            self.cnf.append([-self.var_box(b,i-1,j,t),-self.var_box(b,i-2,j,t+1),self.var_player(i,j,t)])
                            self.cnf.append([-self.var_box(b,i-1,j,t),-self.var_box(b,i-2,j,t+1),self.var_player(i-1,j,t+1)])

        return self.cnf


def decode(model, encoder):
    """
    Decode SAT model into list of moves ('U', 'D', 'L', 'R').

    Args:
        model (list[int]): Satisfying assignment from SAT solver.
        encoder (SokobanEncoder): Encoder object with grid info.

    Returns:
        list[str]: Sequence of moves.
    """
    N, M, T = encoder.N, encoder.M, encoder.T

    # TODO: Map player positions at each timestep to movement directions
    player_path=[]
    out=""
    for t in range(T+1):
        found=False
        for i in range(N):
            for j in range(M):
                if not found and model[encoder.var_player(i, j, t)-1]>0 :
                    player_path.append((i, j))
                    found=True
            if found: pass
    for i in range(1,len(player_path)) :
        dx=player_path[i][0]-player_path[i-1][0]
        dy=player_path[i][1]-player_path[i-1][1]
        if(dx==0 and dy==0) : continue
        elif dx==-1 and dy==0: out+='U'
        elif dx==1 and dy==0:  out+='D'
        elif dx==0 and dy==-1: out+='L'
        elif dx==0 and dy==1:  out+='R'

    if(out=="") : return -1

    return out


def solve_sokoban(grid, T):
    """
    DO NOT MODIFY THIS FUNCTION.

    Solve Sokoban using SAT encoding.

    Args:
        grid (list[list[str]]): Sokoban grid.
        T (int): Max number of steps allowed.

    Returns:
        list[str] or "unsat": Move sequence or unsatisfiable.
    """
    encoder = SokobanEncoder(grid, T)
    cnf = encoder.encode()

    with Solver(name='g3') as solver:
        solver.append_formula(cnf)
        if not solver.solve():
            return -1

        model = solver.get_model()
        if not model:
            return -1

        return decode(model, encoder)


