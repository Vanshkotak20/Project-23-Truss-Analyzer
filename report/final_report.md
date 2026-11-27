# Project 23: Bridge and Truss Structural Analyzer

**School of Engineering, JG University | BTech CSE | Linear Algebra**

## 1. Problem statement and context

Bridges and roofs often use frames made of straight bars connected at joints. For a structure at rest, the forces at each joint must balance. This project builds an educational analyzer that accepts a planar truss, writes its equilibrium equations, solves for bar and support forces, flags singular or unsupported models, and visualizes tension and compression.

The tool assumes straight two-force members, ideal pin joints, static loading and forces applied at joints. It is a learning model, not a substitute for a complete engineering safety assessment.

## 2. Mathematical model

For each joint, the horizontal and vertical force sums are zero:

`sum(Fx) = 0` and `sum(Fy) = 0`.

Each member contributes a unit direction vector at its two endpoint joints. Pin supports add horizontal and vertical reaction unknowns; roller supports add a reaction in their restrained direction. Applied loads become the right-hand side. Stacking all equations gives `A x = b`, where `x` contains member forces and support reactions.

Positive member force is reported as tension; negative member force is compression. Loads use kN, and geometry coordinates use metres.

### Worked example: simple span

The sample triangle has a 10 kN downward apex load, a pin at A, and a vertical roller reaction at B. Symmetry gives vertical reactions of 5 kN at each support. The base member carries 5 kN in tension. Each diagonal carries approximately 7.07 kN in compression. There are six force-balance equations and six unknowns, yielding a full-rank system.

### Stability and singularity

Rank measures the independent rows in the equilibrium matrix. A singular square matrix has determinant zero. A mechanism or missing restraint creates dependent equilibrium equations; redundant members can create non-unique force patterns. The app separately detects inconsistent loads, mechanisms and statically indeterminate force systems using rank and augmented-rank checks. Null spaces provide the homogeneous force directions associated with self-stress; left-null directions reveal dependent equilibrium constraints.

## 3. Algorithms implemented and why they work

`math_engine/linear_algebra.py` implements partial-pivot Gauss-Jordan elimination. It normalizes a pivot row and removes the pivot column from the other rows. The resulting reduced system exposes pivot columns, rank, free variables and inconsistent zero rows. No NumPy operation is used by the application solver.

The determinant routine uses row swaps and elimination; every row swap flips the determinant sign, and the product of pivots gives the determinant. Rank is the number of pivots. The null-space routine assigns each free variable in turn and solves pivot variables from the reduced rows.

`math_engine/equilibrium.py` computes member unit vectors, inserts reaction columns, creates two rows per joint, then classifies the result using rank and augmented rank. NumPy is used only by tests as a validation reference.

## 4. Database design

The application stores data in SQLite (`data/truss_analyzer.sqlite3`). The schema is defined in `db/schema.sql`.

| Table | Stored information |
|---|---|
| `designs` | Design name and timestamps |
| `joints` | Joint label, coordinates, and support type |
| `members` | Member label and its two endpoint joints |
| `loads` | Horizontal and vertical load at a joint |
| `member_forces` | Saved member force and state (tension, compression, zero) |

Foreign keys tie members, loads and results to their design and joints. Saving an edited design replaces its joint, member, load and result rows in a database transaction.

## 5. Data structures and complexity

The truss graph uses an adjacency list, so storage is proportional to joints plus bars: `O(V + E)`. Breadth-first search finds connected components in `O(V + E)` and catches isolated joints. Member forces are sorted by absolute magnitude with a from-scratch merge sort in `O(M log M)` time and `O(M)` additional storage.

## 6. Results, validation and limitations

The application includes three examples: a stable simple span bridge, a stable king post truss, and an unstable square frame with a singular equilibrium matrix. Members are colored blue for tension and red for compression; near-zero forces are shown in a neutral color. The results view displays reactions, member forces, rank, determinant (for square systems), equations, and the coefficient matrix.

The 22-test suite covers normal, edge and library-comparison cases for determinant, rank, Gaussian elimination, and null-space calculations. Additional tests cover the hand-solved bridge and king-post examples, the singular frame, graph traversal and sorting, SQLite persistence, and SQL seed data. The Streamlit smoke check runs all three examples. Validation commands are `python -m unittest discover -s tests -v` and `python tests/streamlit_smoke.py`.

Limitations: this model does not calculate member stress from material area, buckling, deformation, connection failure, fatigue, load combinations or code safety factors. A stable linear equilibrium solution does not by itself establish that a real bridge is safe.

## 7. Linear Algebra concept map

| Concept | Where it appears | Why it works here |
|---|---|---|
| Systems of equations | Two force balances at every joint | Static equilibrium gives linear constraints on unknown axial forces |
| Matrix operations | The global coefficient matrix | Stacking joint equations gives one consistent system to solve |
| Gaussian elimination | The solver | Row operations preserve the solution set while revealing pivots and unknowns |
| Determinant | Square equilibrium matrices | A zero determinant signals that the square system is singular |
| Rank | Stability and uniqueness messages | Rank counts independent constraints and distinguishes missing information |
| Homogeneous systems / null space | Self-stress and force ambiguity | Nonzero vectors satisfying `A x = 0` identify force changes that leave joint balance unchanged |
| Graphs | Joint and member model | Vertices and edges represent connectivity and support graph traversal |

## 8. Team contributions and references

Team member names and individual contributions were not supplied. Before submission, add the real team names and the rotation of Math Lead, Data Lead, Systems Lead, and Documentation/QA Lead. All team members should be able to explain the equations and code in the viva.

Reference: *Linear Algebra: Project Handbook*, School of Engineering, JG University, BTech CSE, supplied with the assignment brief. Project problem statement: Project 23, Bridge and Truss Structural Analyzer.
