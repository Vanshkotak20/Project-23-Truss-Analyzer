PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS designs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS joints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    design_id INTEGER NOT NULL REFERENCES designs(id) ON DELETE CASCADE,
    label TEXT NOT NULL,
    x REAL NOT NULL,
    y REAL NOT NULL,
    support_type TEXT NOT NULL DEFAULT 'none'
        CHECK (support_type IN ('none', 'pin', 'roller_y', 'roller_x')),
    UNIQUE (design_id, label),
    UNIQUE (id, design_id)
);

CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    design_id INTEGER NOT NULL REFERENCES designs(id) ON DELETE CASCADE,
    label TEXT NOT NULL,
    start_joint_id INTEGER NOT NULL,
    end_joint_id INTEGER NOT NULL,
    CHECK (start_joint_id <> end_joint_id),
    UNIQUE (design_id, label),
    UNIQUE (id, design_id),
    FOREIGN KEY (start_joint_id, design_id) REFERENCES joints(id, design_id) ON DELETE CASCADE,
    FOREIGN KEY (end_joint_id, design_id) REFERENCES joints(id, design_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS loads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    design_id INTEGER NOT NULL REFERENCES designs(id) ON DELETE CASCADE,
    joint_id INTEGER NOT NULL,
    fx REAL NOT NULL DEFAULT 0,
    fy REAL NOT NULL DEFAULT 0,
    FOREIGN KEY (joint_id, design_id) REFERENCES joints(id, design_id) ON DELETE CASCADE,
    UNIQUE (design_id, joint_id)
);

CREATE TABLE IF NOT EXISTS member_forces (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    design_id INTEGER NOT NULL REFERENCES designs(id) ON DELETE CASCADE,
    member_id INTEGER NOT NULL,
    force_kn REAL NOT NULL,
    force_type TEXT NOT NULL CHECK (force_type IN ('TENSION', 'COMPRESSION', 'ZERO')),
    FOREIGN KEY (member_id, design_id) REFERENCES members(id, design_id) ON DELETE CASCADE,
    UNIQUE (design_id, member_id)
);

CREATE INDEX IF NOT EXISTS idx_joints_design ON joints(design_id);
CREATE INDEX IF NOT EXISTS idx_members_design ON members(design_id);
CREATE INDEX IF NOT EXISTS idx_loads_design ON loads(design_id);
CREATE INDEX IF NOT EXISTS idx_member_forces_design ON member_forces(design_id);
