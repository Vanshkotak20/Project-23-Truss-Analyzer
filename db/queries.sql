-- List saved truss designs, newest edits first.
SELECT id, name, created_at, updated_at
FROM designs
ORDER BY updated_at DESC;

-- Read joint coordinates, support types, and applied loads for one design.
SELECT j.label, j.x, j.y, j.support_type, COALESCE(l.fx, 0) AS fx, COALESCE(l.fy, 0) AS fy
FROM joints AS j
LEFT JOIN loads AS l ON l.joint_id = j.id AND l.design_id = j.design_id
WHERE j.design_id = ?
ORDER BY j.id;

-- List members with their joint labels and most recently saved forces.
SELECT m.label, j1.label AS start_joint, j2.label AS end_joint,
       mf.force_kn, mf.force_type
FROM members AS m
JOIN joints AS j1 ON j1.id = m.start_joint_id AND j1.design_id = m.design_id
JOIN joints AS j2 ON j2.id = m.end_joint_id AND j2.design_id = m.design_id
LEFT JOIN member_forces AS mf ON mf.member_id = m.id AND mf.design_id = m.design_id
WHERE m.design_id = ?
ORDER BY m.id;

-- Find the most heavily loaded members by absolute axial force.
SELECT m.label, mf.force_kn, mf.force_type
FROM member_forces AS mf
JOIN members AS m ON m.id = mf.member_id AND m.design_id = mf.design_id
WHERE mf.design_id = ?
ORDER BY ABS(mf.force_kn) DESC;
