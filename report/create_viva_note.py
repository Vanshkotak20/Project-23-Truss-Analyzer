"""Create a student-friendly four-person viva note for Project 23."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageBreak, PageTemplate, Paragraph, Preformatted,
    Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf" / "Project_23_Four_Person_Viva_Note.pdf"
INK = colors.HexColor("#26342B")
GREEN = colors.HexColor("#426B50")
MUTED = colors.HexColor("#657067")
PALE = colors.HexColor("#E7EEE4")
CODE_BG = colors.HexColor("#F1F4F0")
LINE = colors.HexColor("#DCE1D8")


class NoteDoc(BaseDocTemplate):
    def __init__(self, filename):
        super().__init__(filename, pagesize=A4, leftMargin=17 * mm, rightMargin=17 * mm,
                         topMargin=17 * mm, bottomMargin=17 * mm, title="Project 23 Four-Person Viva Note")
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="body")
        self.addPageTemplates([PageTemplate(id="pages", frames=[frame], onPage=self.decorate)])

    def decorate(self, canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(LINE)
        canvas.line(17 * mm, 13 * mm, A4[0] - 17 * mm, 13 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(17 * mm, 8.5 * mm, "PROJECT 23  |  FOUR-PERSON VIVA NOTE")
        canvas.drawRightString(A4[0] - 17 * mm, 8.5 * mm, str(doc.page))
        canvas.restoreState()


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Title2", parent=styles["Title"], fontName="Helvetica-Bold",
                          fontSize=23, leading=27, textColor=INK, alignment=TA_CENTER, spaceAfter=5))
styles.add(ParagraphStyle(name="SubTitle2", parent=styles["Normal"], fontSize=10, leading=14,
                          textColor=MUTED, alignment=TA_CENTER, spaceAfter=13))
styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontName="Helvetica-Bold",
                          fontSize=15, leading=19, textColor=GREEN, spaceBefore=7, spaceAfter=6))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontName="Helvetica-Bold",
                          fontSize=10.5, leading=13, textColor=INK, spaceBefore=5, spaceAfter=3))
styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontSize=9.2, leading=13,
                          textColor=INK, spaceAfter=5))
styles.add(ParagraphStyle(name="Smallx", parent=styles["BodyText"], fontSize=8.1, leading=10.5,
                          textColor=MUTED, spaceAfter=3))
styles.add(ParagraphStyle(name="Callout", parent=styles["BodyText"], fontSize=9, leading=13,
                          textColor=INK, leftIndent=4, rightIndent=4, spaceAfter=2))
styles.add(ParagraphStyle(name="CodeBlock", fontName="Courier", fontSize=7.2, leading=9,
                          textColor=INK, leftIndent=2, rightIndent=2))


def p(text, style="Bodyx"):
    return Paragraph(text, styles[style])


def codebox(text):
    table = Table([[Preformatted(text.strip("\n"), styles["CodeBlock"])]], colWidths=[176 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def callout(text):
    table = Table([[p(text, "Callout")]], colWidths=[176 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALE),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def role_header(number, title, files):
    return [p(f"PERSON {number}  |  {title}", "H1x"), p(f"Project files to open: {files}", "Smallx")]


story = [
    Spacer(1, 5 * mm),
    p("PROJECT 23", "Title2"),
    p("Bridge and Truss Structural Analyzer", "Title2"),
    p("A short project overview, linear algebra connection, and four-person code walkthrough", "SubTitle2"),
    p("1. What is the main purpose?", "H1x"),
    p("A truss is a frame made from straight bars joined at points called joints. Bridges and roofs use trusses because connected bars can carry loads. This project is an educational program that estimates the force carried by each bar for a structure that is at rest."),
    p("The user enters joint coordinates, which joints have supports, which joints are connected by bars, and any outside loads. The program calculates the bar forces and support reactions, draws the truss, and marks bars as tension, compression, or approximately zero force. A design and its latest calculated forces can also be saved in a local SQLite database."),
    p("Why is this useful?", "H2x"),
    p("Looking only at a drawing does not tell us how much force each bar carries. The analyzer turns the drawing and loads into equations, solves those equations, then presents the answer in a form a student can inspect."),
    p("2. How the program works", "H1x"),
    callout("<b>Enter the truss</b>  ->  <b>Build force equations</b>  ->  <b>Solve the matrix</b>  ->  <b>Show forces and stability</b>  ->  <b>Save or reopen the design</b>"),
    Spacer(1, 5),
    p("At each joint, horizontal forces must add to zero and vertical forces must add to zero. The program uses the joint coordinates to find the direction of each bar, adds the unknown support reactions, and creates two equations for every joint."),
    p("Worked example: three joints (A, B, C) create six balance equations. The unknowns are three bar forces and three support reactions. For a symmetric 10 kN downward load at C, the example finds 5 kN upward at each support, 5 kN tension in the base bar, and about 7.07 kN compression in each diagonal."),
    p("What the result labels mean", "H2x"),
    p("<b>Tension:</b> the bar is being pulled. <b>Compression:</b> the bar is being pushed. <b>Stable, unique solution:</b> the equations give one force answer for this model and load. <b>Singular or unstable:</b> the equations do not provide a unique stable force answer. A singular result is a warning about the model, not proof that a real structure is safe or unsafe."),
    PageBreak(),
    p("3. Where Linear Algebra is used", "H1x"),
    p("Every unknown force is a variable. Each joint supplies two linear equations, so all the equations can be stacked into one matrix equation: <b>A x = b</b>. The entries in A come from bar directions and supports; x contains member forces and reactions; b contains the applied loads with the balance sign convention."),
    p("Readable excerpt of the equilibrium calculation (simplified from the source)", "H2x"),
    codebox('''# For a bar meeting this joint, find its direction components.\ndx = other_x - joint_x\ndy = other_y - joint_y\nlength = hypot(dx, dy)\n\n# Put the x or y direction into this joint equation.\ncomponent = dx if axis == "x" else dy\nrow[member_index] = component / length\n\n# Move the external load to the right side of A x = b.\nrhs.append(-load_component)'''),
    p("In simple language: the bar direction becomes a number in the matrix. Multiplying that direction number by the unknown bar force gives that bar's horizontal or vertical contribution at the joint. The right side stores the known outside load."),
    p("From-scratch row reduction", "H2x"),
    codebox('''# Choose the strongest available pivot in this column.\nbest = max(range(pivot_row, len(work)),\n          key=lambda r: abs(work[r][column]))\nwork[pivot_row], work[best] = work[best], work[pivot_row]\n\n# Make the pivot equal to 1, then clear it from other rows.\npivot = work[pivot_row][column]\nwork[pivot_row] = [v / pivot for v in work[pivot_row]]\nfor r, row in enumerate(work):\n    if r != pivot_row:\n        factor = row[column]\n        work[r] = [v - factor * pv\n                   for v, pv in zip(row, work[pivot_row])]'''),
    p("This is Gauss-Jordan elimination with partial pivoting. It uses row swaps and row arithmetic to reveal the unknowns. The application performs this itself; NumPy is used only in tests to compare answers."),
    p("Other Linear Algebra ideas", "H2x"),
    p("<b>Rank</b> counts independent equations. <b>Determinant</b> is calculated for square matrices; zero means that square matrix is singular. <b>Null space</b> describes changes in unknowns that leave the left side A x equal to zero, helping identify non-unique force patterns. The app also compares the rank of A with the augmented system [A|b] to detect loads that cannot be balanced."),
    p("Important limitation", "H2x"),
    p("The project models a planar, static truss with ideal pin joints and straight, two-force bars. It does not calculate material stress, buckling, fatigue, connection failure, or certify a real bridge."),
    PageBreak(),
    *role_header(1, "MATH AND SOLVER BACKEND", "math_engine/equilibrium.py; math_engine/linear_algebra.py"),
    p("Purpose: translate geometry and supports into A x = b, solve the unknown forces, and classify member forces and system stability."),
    p("Code to show: in equilibrium.py find <b>build_equilibrium_system</b> and <b>analyze_truss</b>. In linear_algebra.py find <b>_rref</b>, <b>solve_linear_system</b>, <b>determinant</b>, <b>matrix_rank</b>, and <b>null_space_basis</b>."),
    codebox('''# Row-reduction step from linear_algebra.py\npivot = work[pivot_row][column]\nwork[pivot_row] = [value / pivot for value in work[pivot_row]]\nfor row_index, row in enumerate(work):\n    if row_index != pivot_row:\n        factor = row[column]\n        work[row_index] = [value - factor * pv\n            for value, pv in zip(row, work[pivot_row])]'''),
    p("What to explain: we normalize one pivot row, then remove that pivot value from the other rows. Repeating this exposes the solution. The solver also recognizes unique, infinite, or inconsistent systems."),
    callout("<b>Viva answer:</b> “I am presenting the math backend. The equilibrium module creates two force-balance equations at each joint. Our linear algebra module solves the matrix from scratch and uses rank, determinant, and null space to help describe whether a force solution is unique.”"),
    p("Useful demo: show the six equations and six unknowns for the simple span. Point to the result: M1 = 5 kN tension, M2 and M3 about 7.07 kN compression, and 5 kN upward at each support."),
    Spacer(1, 6),
    *role_header(2, "DATABASE BACKEND", "db/schema.sql; db/database.py"),
    p("Purpose: persist designs and results in SQLite so the user can save and reopen their work."),
    p("Code to show: schema.sql has the five tables: designs, joints, members, loads, and member_forces. In database.py show <b>save_design</b>, <b>load_design</b>, and <b>list_designs</b>."),
    codebox('''# Insert a new design record (database.py)\ncursor = connection.execute(\n    "INSERT INTO designs(name) VALUES (?)",\n    (name.strip() or "Untitled truss",)\n)\ndesign_id = int(cursor.lastrowid)\n\n# The schema links each member to its design and joints.\nCREATE TABLE members (\n    id INTEGER PRIMARY KEY AUTOINCREMENT,\n    design_id INTEGER NOT NULL REFERENCES designs(id),\n    label TEXT NOT NULL,\n    start_joint_id INTEGER NOT NULL,\n    end_joint_id INTEGER NOT NULL\n);'''),
    p("What to explain: tables split the information into clear categories. Foreign keys connect members to joints and designs. Saving uses a database transaction so the related records are saved together."),
    callout("<b>Viva answer:</b> “I am presenting the SQLite data layer. I worked with the schema and save/load functions. The database keeps each design, its joints, bars, loads, and latest member-force results organized so the app can reopen a saved analysis.”"),
    PageBreak(),
    *role_header(3, "FRONTEND AND VISUALIZATION", "app/streamlit_app.py; app/visualization.py"),
    p("Purpose: provide the screens where the user enters or loads a truss, starts analysis, and reads the diagram and results."),
    p("Code to show: in streamlit_app.py find the <b>st.data_editor</b> controls for joints and members, the Analyze button, and the call to <b>analyze_truss</b>. In visualization.py show <b>plot_truss</b>."),
    codebox('''# The user edits the joint and member tables.\njoint_frame = st.data_editor(..., num_rows="dynamic")\nmember_frame = st.data_editor(..., num_rows="dynamic")\n\n# Clicking Analyze sends the entered model to the solver.\nif analyze_clicked:\n    model_joints, model_members, model_loads = _current_model(\n        joint_frame, member_frame)\n    st.session_state.last_analysis = analyze_truss(\n        model_joints, model_members, model_loads)\n\n# Draw the truss and show its analysis.\nfigure = plot_truss(joints, members, loads, analysis)\nst.pyplot(figure, width="stretch")'''),
    p("What to explain: Streamlit turns Python into a usable web app. Data editors let the user change rows. The button passes the current entries to the math engine. The drawing and result tables display the returned forces, reactions, equations, rank, and determinant."),
    callout("<b>Viva answer:</b> “I am presenting the frontend and visualization. The user enters or loads the truss in the Streamlit interface. When Analyze is clicked, the interface calls the solver and shows the force diagram and results. Blue means tension; red means compression.”"),
    p("Demo: load Simple span bridge and click Analyze truss; optionally load Unstable square frame to show singular-system reporting."),
    Spacer(1, 6),
    *role_header(4, "GRAPH, TESTING, AND DOCUMENTATION", "ds/graph.py; tests/; README.md; report/"),
    p("Purpose: inspect connectivity, sort members by force, verify expected behavior, and explain the project clearly."),
    p("Code to show: graph.py defines <b>TrussGraph</b> using an adjacency list and <b>connected_components</b> using breadth-first search. The <b>sort_members_by_force</b> function uses merge sort. Tests show expected values for stable and singular examples."),
    codebox('''# Breadth-first search visits connected joints.\nqueue = deque([start])\nseen.add(start)\nwhile queue:\n    node = queue.popleft()\n    for neighbor, _ in self.adjacency[node]:\n        if neighbor not in seen:\n            seen.add(neighbor)\n            queue.append(neighbor)'''),
    p("What to explain: the graph helps find disconnected or isolated joints. Merge sort orders bars by force size. Tests check known answers, edge cases, NumPy comparisons, graph operations, and database saving/loading."),
    callout("<b>Viva answer:</b> “I am presenting the graph and testing. The graph checks which joints are connected, and merge sort ranks bars by force. Our tests check expected forces, singular examples, and database behavior. I also helped explain setup and results in the documentation.”"),
    p("Team flow: frontend gathers the truss; math backend solves it; database stores it; graph, tests, and documentation help inspect and explain it. Before the viva, replace Person 1-4 with your names and describe your actual and shared work accurately. Follow the handbook when disclosing AI use.", "Smallx"),
]


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    NoteDoc(str(OUTPUT)).build(story)
    print(OUTPUT)
