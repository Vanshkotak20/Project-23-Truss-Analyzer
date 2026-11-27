# Project 23: Bridge and Truss Structural Analyzer

An educational truss-analysis application for **BTech CSE Linear Algebra**. Enter joints, members, supports and loads; the app builds the joint equilibrium system `A x = b`, solves it with a from-scratch Gaussian-elimination implementation, and shows the member forces as tension, compression or zero force.

The primary app is the Python/Streamlit version in `app/`. The earlier HTML/JavaScript proof of concept is retained in `prototype/` for reference.

## Run the application

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

The app creates its SQLite database at `data/truss_analyzer.sqlite3` the first time it runs. The database is local to this project folder.

## Try the examples

The sidebar has three examples:

1. **Simple span bridge** - three joints and a 10 kN load. The base member is in tension; the two diagonal members are in compression.
2. **King post truss** - seven members and two loads. It demonstrates a larger, full-rank equilibrium system and includes a zero-force member for the selected load case.
3. **Unstable square frame** - the repeated bar and unbraced frame produce a singular system. The app reports the failed equilibrium and matrix rank instead of treating the structure as a normal stable solution.

### Sample analysis output

![Simple span bridge result with tension and compression members](docs/screenshots/simple-span-result.png)

## Where linear algebra is used

- **Linear system:** Each joint contributes horizontal and vertical balance equations. Member forces and support reactions are the unknown vector `x`.
- **Gaussian elimination:** `math_engine/linear_algebra.py` implements partial-pivot row reduction without NumPy.
- **Rank and determinant:** The app checks the number of independent balance equations. A singular square matrix has determinant zero; a rank-deficient equilibrium matrix signals a mechanism or missing restraint. A nontrivial null space of the coefficient matrix represents non-unique force patterns.
- **Homogeneous system:** The null space solves `A x = 0`, which is used to reason about self-stress. The left null space (`A^T y = 0`) identifies dependent equilibrium rows and mechanism directions.

The assumptions are a planar, static pin-jointed truss with straight two-force members. The tool is for learning; it does not size materials, check buckling, or certify a real structure.

## Database

SQLite is the application data store. `db/schema.sql` defines:

- `designs`: saved truss name and timestamps.
- `joints`: coordinates and support type for each design.
- `members`: member endpoints.
- `loads`: horizontal and vertical loads at joints.
- `member_forces`: most recently saved axial force and force state for each member.

The Streamlit app reads saved designs from SQLite and writes designs and analysis results back to it. CSV is not used as a data store.
`db/sample_data.sql` provides a one-time sample seed for a fresh database. `db/queries.sql` contains example queries for designs, joints, loads, members, saved forces, and force sorting.

## DSA

- `ds/graph.py` stores joints and members as an adjacency-list graph. Breadth-first search finds connected components in `O(V + E)` time and identifies isolated joints.
- A merge sort orders members by absolute force in `O(M log M)` time. This helps inspect the most heavily loaded members first.

## Tests and validation

The tests use Python's built-in `unittest` runner. NumPy is imported **only in tests** to validate the from-scratch determinant, rank and solver on comparison cases.

```powershell
python -m unittest discover -s tests -v
```

Coverage includes normal cases, edge cases (singular, inconsistent, empty, and malformed input), comparisons against NumPy, truss examples, graph operations, SQLite round trips, and SQL sample data. The current suite contains 22 tests. A Streamlit smoke check exercises all three example flows:

```powershell
python tests/streamlit_smoke.py
```

## Project structure

```text
app/                    Streamlit interface, visualization, and editable inputs
math_engine/            From-scratch linear algebra and equilibrium model
db/                     SQLite schema and persistence layer
ds/                     Graph, breadth-first search, and merge sort
tests/                  Unit tests and NumPy validation cases
report/                 Phase explanation, final report source, and PDF generator
docs/screenshots/       Sample analyzer output used in the README
output/                 Final report and presentation deliverables
```

## Phase explanation: where is Linear Algebra used here and why does it work?

At each joint, the bars and supports exert forces. Since the truss is static, the horizontal and vertical components at every joint sum to zero. These balance rules are linear in the unknown member and reaction forces, so all joint equations can be stacked into `A x = b`. Gaussian elimination solves that system. Rank reveals how much independent information the equations contain; determinant zero identifies a singular square system. Null-space analysis separates non-unique force patterns from dependent equilibrium constraints. The model works because bar directions are fixed by the entered geometry and each ideal pin-jointed member carries one axial force along its length.

## Submission checklist

- [x] Python application with Streamlit.
- [x] SQLite database with project tables.
- [x] From-scratch Gaussian elimination, rank, determinant, and null-space routines.
- [x] NumPy comparison tests kept separate from the application math engine.
- [x] Graph representation, connected-component traversal, and force sorting.
- [x] Three example trusses, including a singular unstable frame.
- [x] README, phase explanation, final report source and PDF.
- [ ] Add the actual team member names, role rotation, and individual contribution record before submission.
- [ ] Commit the project regularly to the course Git repository.
