"""Build the final project report PDF from the handbook-aligned report content."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf" / "Project_23_Truss_Analyzer_Report.pdf"
INK = colors.HexColor("#26342B")
GREEN = colors.HexColor("#426B50")
MUTED = colors.HexColor("#657067")
PALE = colors.HexColor("#E7EEE4")
LINE = colors.HexColor("#DCE1D8")


class NumberedDocTemplate(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        frame = Frame(18 * mm, 18 * mm, A4[0] - 36 * mm, A4[1] - 36 * mm, id="normal")
        self.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=self.decorate)])

    def decorate(self, canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(.6)
        canvas.line(18 * mm, 14 * mm, A4[0] - 18 * mm, 14 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(18 * mm, 9 * mm, "PROJECT 23  ·  TRUSS ANALYZER")
        canvas.drawRightString(A4[0] - 18 * mm, 9 * mm, f"{doc.page}")
        canvas.restoreState()


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=26,
                              leading=31, textColor=INK, alignment=TA_LEFT, spaceAfter=8))
    styles.add(ParagraphStyle(name="SubTitle", parent=styles["Normal"], fontName="Helvetica", fontSize=11,
                              leading=16, textColor=MUTED, spaceAfter=20))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=15,
                              leading=19, textColor=GREEN, spaceBefore=13, spaceAfter=7, keepWithNext=True))
    styles.add(ParagraphStyle(name="SubSection", parent=styles["Heading3"], fontName="Helvetica-Bold", fontSize=11,
                              leading=14, textColor=INK, spaceBefore=8, spaceAfter=4, keepWithNext=True))
    styles.add(ParagraphStyle(name="BodyClean", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.5,
                              leading=14, textColor=INK, spaceAfter=7))
    styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.3,
                              leading=11, textColor=INK))
    styles.add(ParagraphStyle(name="CellHead", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=8.4,
                              leading=10.5, textColor=colors.white))
    styles.add(ParagraphStyle(name="CellBody", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.2,
                              leading=10.7, textColor=INK))
    body = styles["BodyClean"]
    story = [Spacer(1, 12 * mm), Paragraph("Project 23: Bridge and Truss<br/>Structural Analyzer", styles["CoverTitle"]),
             Paragraph("School of Engineering, JG University · BTech CSE · Linear Algebra", styles["SubTitle"]),
             Paragraph("A handbook-aligned project report", styles["Section"]),
             Paragraph("This report explains the problem, mathematical model, from-scratch algorithms, SQLite design, graph structures, validation plan, results, and limits of the truss analyzer.", body)]

    def section(title, paragraphs):
        story.append(Paragraph(title, styles["Section"]))
        for value in paragraphs:
            story.append(Paragraph(value, body))

    def table(headers, rows, widths):
        data = [[Paragraph(cell, styles["CellHead"]) for cell in headers]]
        data += [[Paragraph(str(cell), styles["CellBody"]) for cell in row] for row in rows]
        t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), GREEN),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7F3")]),
            ("GRID", (0, 0), (-1, -1), .35, LINE),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.extend([t, Spacer(1, 4 * mm)])

    section("1. Problem statement and context", [
        "Bridges and roofs often use frames made of straight bars connected at joints. For a structure at rest, the forces at each joint must balance. This project builds an educational analyzer that accepts a planar truss, writes its equilibrium equations, solves for bar and support forces, flags singular or unsupported models, and visualizes tension and compression.",
        "The model assumes straight two-force members, ideal pin joints, static loading, and forces applied at joints. It is intended for learning and does not replace a complete engineering safety assessment.",
    ])
    section("2. Mathematical model", [
        "For each joint, the horizontal and vertical force sums are zero: <b>sum(Fx) = 0</b> and <b>sum(Fy) = 0</b>. Member direction vectors and support reaction directions form the coefficient matrix. Applied loads form the right-hand side. Stacking the equations gives <b>A x = b</b>, where x contains member forces and support reactions.",
        "Positive member force is reported as tension; negative force is compression. Loads use kN, and geometry coordinates use metres.",
    ])
    story.append(Paragraph("Worked example: simple span", styles["SubSection"]))
    story.append(Paragraph("The sample triangle has a 10 kN downward apex load, a pin at A, and a vertical roller at B. Symmetry gives 5 kN upward at each support. The base member carries 5 kN tension. Each diagonal carries approximately 7.07 kN compression. There are six equations and six unknowns, producing a full-rank system.", body))
    story.append(Paragraph("Rank, determinant, and null space", styles["SubSection"]))
    story.append(Paragraph("Rank counts independent equations. A singular square matrix has determinant zero. A mechanism or missing restraint creates dependent equilibrium equations; redundant members can create non-unique force patterns. The app checks the rank of A and the augmented system [A|b] to distinguish mechanisms, redundant force systems, and loads that cannot be balanced. Null spaces describe homogeneous force directions; left-null directions reveal dependent equilibrium rows.", body))

    story.append(PageBreak())
    section("3. Algorithms implemented and why they work", [
        "<b>Gaussian elimination:</b> the from-scratch Gauss-Jordan solver uses partial pivoting, normalizes each pivot row, and removes that pivot from other rows. It exposes pivot columns, rank, free variables, and inconsistent rows. NumPy is not used by the application solver.",
        "<b>Determinant and rank:</b> row swaps flip the determinant sign; elimination pivots multiply to give the determinant. The number of independent pivots is matrix rank.",
        "<b>Null space:</b> the solver sets each free variable in turn and computes pivot variables from the reduced matrix. This produces basis vectors for homogeneous solutions.",
        "<b>Truss equilibrium:</b> member unit vectors are computed from joint coordinates. Two rows per joint are assembled, then rank and augmented rank are used to describe stability and solvability.",
    ])

    section("4. Database design", [
        "The Streamlit application stores designs in SQLite at data/truss_analyzer.sqlite3. Foreign keys connect each design to its joints, members, loads, and saved member-force results. Saving an edited design replaces its related rows in one transaction.",
    ])
    table(["Table", "Stored information"], [
        ["designs", "Design name and timestamps"],
        ["joints", "Joint label, coordinates, and support type"],
        ["members", "Member label and its endpoint joints"],
        ["loads", "Horizontal and vertical load at a joint"],
        ["member_forces", "Saved member force and tension/compression/zero state"],
    ], [39 * mm, 135 * mm])

    section("5. Data structures and complexity", [
        "The truss graph uses an adjacency list with O(V + E) storage. Breadth-first search finds connected components and isolated joints in O(V + E) time. A from-scratch merge sort orders bars by absolute force in O(M log M) time and O(M) extra storage.",
    ])

    section("6. Results, validation, and limitations", [
        "The application includes a simple span bridge, a king post truss, and an unstable square frame. Member colors show tension, compression, or near-zero force. The results view presents reactions, member forces, equations, the coefficient matrix, rank, determinant when square, graph connectivity, and force sorting.",
        "The 22-test suite covers normal, edge, and NumPy-comparison cases for determinant, rank, Gaussian elimination, and null-space calculations. Further checks cover hand-solved truss examples, singularity, graph operations, sorting, SQLite persistence, and SQL seed data. All tests passed with <b>python -m unittest discover -s tests -v</b>. The Streamlit smoke check ran all three examples successfully.",
        "Limitations: the analyzer does not calculate stress from material area, buckling, deformation, connection failure, fatigue, load combinations, or code safety factors. A stable linear equilibrium solution alone does not prove a real bridge is safe.",
    ])

    section("7. Linear Algebra concept map", [])
    table(["Concept", "Where used", "Why it works here"], [
        ["Systems of equations", "Two balances at each joint", "Static equilibrium gives linear constraints on unknown forces"],
        ["Matrix operations", "Global coefficient matrix", "All joint equations become one system"],
        ["Gaussian elimination", "From-scratch solver", "Row operations reveal pivots and preserve the solution set"],
        ["Determinant", "Square equilibrium matrix", "Zero signals a singular square system"],
        ["Rank", "Stability and uniqueness", "Counts independent constraints"],
        ["Homogeneous systems", "Self-stress and force ambiguity", "Null-space vectors leave joint balance unchanged"],
        ["Graphs", "Joint-member connectivity", "Vertices and edges support traversal and sorting"],
    ], [42 * mm, 52 * mm, 80 * mm])

    section("8. Team contributions and references", [
        "The team member names and individual contributions were not supplied. Before submission, add the actual names and the rotation of Math Lead, Data Lead, Systems Lead, and Documentation/QA Lead. Every team member should be able to explain the equations and code in the viva.",
        "Reference: <i>Linear Algebra: Project Handbook</i>, School of Engineering, JG University, BTech CSE, supplied with the assignment brief. Project problem statement: Project 23, Bridge and Truss Structural Analyzer.",
    ])

    doc = NumberedDocTemplate(str(OUTPUT), pagesize=A4, title="Project 23: Truss Analyzer Report",
                              author="Project 23 Team", leftMargin=18 * mm, rightMargin=18 * mm,
                              topMargin=18 * mm, bottomMargin=20 * mm)
    doc.build(story)
    print(OUTPUT)


if __name__ == "__main__":
    build()
