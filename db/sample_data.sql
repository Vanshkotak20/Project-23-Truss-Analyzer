-- Run once against a fresh database to insert the simple span bridge example.
-- The interactive app loads examples from app/streamlit_app.py and saves them
-- through the normal SQLite repository code.
INSERT INTO designs (id, name) VALUES (1, 'Sample simple span bridge');

INSERT INTO joints (id, design_id, label, x, y, support_type) VALUES
  (1, 1, 'A', 0, 0, 'pin'),
  (2, 1, 'B', 6, 0, 'roller_y'),
  (3, 1, 'C', 3, 3, 'none');

INSERT INTO members (id, design_id, label, start_joint_id, end_joint_id) VALUES
  (1, 1, 'M1', 1, 2),
  (2, 1, 'M2', 1, 3),
  (3, 1, 'M3', 2, 3);

INSERT INTO loads (design_id, joint_id, fx, fy) VALUES (1, 3, 0, -10);
