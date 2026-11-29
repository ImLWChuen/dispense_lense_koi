"""Add user roles, department, timestamps, and seed admin user

Revision ID: 0009_user_roles_admin
Revises: 0008_observation_metadata
Create Date: 2026-09-20 17:30:00.000000+00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import text


# revision identifiers, used by Alembic.
revision: str = "0009_user_roles_admin"
down_revision: Union[str, None] = "0008_observation_metadata"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add role column
    op.add_column(
        "users",
        sa.Column(
            "role",
            sa.String(length=64),
            nullable=False,
            server_default="technician",
            comment="User role (e.g. admin, engineer, technician, viewer)",
        ),
    )
    # 2. Add department column
    op.add_column(
        "users",
        sa.Column(
            "department",
            sa.String(length=128),
            nullable=True,
            comment="Employee assigned department / production line",
        ),
    )
    # 3. Add created_at column
    op.add_column(
        "users",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
            comment="Account creation timestamp",
        ),
    )
    # 4. Add last_login column
    op.add_column(
        "users",
        sa.Column(
            "last_login",
            sa.DateTime(timezone=True),
            nullable=True,
            comment="Last successful login timestamp",
        ),
    )

    # 5. Seed / update existing users with appropriate roles and departments
    conn = op.get_bind()
    conn.execute(
        text(
            """
            INSERT INTO users (id, email, hashed_password, first_name, last_name, role, department, is_active)
            VALUES ('usr-admin-01', 'admin@example.com', '$2b$12$uZOtfkg9LLisgEWpzQBlv.GpgBo0.SPKBlt2DMhHFXcnN2m06ZSz.', 'System', 'Admin', 'admin', 'Executive & Operations Oversight', true)
            ON CONFLICT (email) DO UPDATE
            SET role = 'admin',
                first_name = COALESCE(users.first_name, 'System'),
                last_name = COALESCE(users.last_name, 'Admin'),
                department = 'Executive & Operations Oversight';
            """
        )
    )
    conn.execute(
        text(
            """
            INSERT INTO users (id, email, hashed_password, first_name, last_name, role, department, is_active)
            VALUES ('usr-tech-01', 'tech@example.com', '$2b$12$uZOtfkg9LLisgEWpzQBlv.GpgBo0.SPKBlt2DMhHFXcnN2m06ZSz.', 'Alex', 'Chen', 'technician', 'SMT Line 1 - Dispensing', true)
            ON CONFLICT (email) DO UPDATE
            SET role = 'technician',
                first_name = COALESCE(users.first_name, 'Alex'),
                last_name = COALESCE(users.last_name, 'Chen'),
                department = 'SMT Line 1 - Dispensing';
            """
        )
    )
    conn.execute(
        text(
            """
            INSERT INTO users (id, email, hashed_password, first_name, last_name, role, department, is_active)
            VALUES ('usr-viewer-01', 'viewer@example.com', '$2b$12$uZOtfkg9LLisgEWpzQBlv.GpgBo0.SPKBlt2DMhHFXcnN2m06ZSz.', 'Marcus', 'Vance', 'viewer', 'Quality Audit & Compliance', true)
            ON CONFLICT (email) DO UPDATE
            SET role = 'viewer',
                first_name = COALESCE(users.first_name, 'Marcus'),
                last_name = COALESCE(users.last_name, 'Vance'),
                department = 'Quality Audit & Compliance';
            """
        )
    )
    conn.execute(
        text(
            """
            INSERT INTO users (id, email, hashed_password, first_name, last_name, role, department, is_active)
            VALUES ('usr-engineer-01', 'sarah.mitchell@example.com', '$2b$12$Zp7BBSvf6WMWJwMlEqQBnetvwWOO.XepMF2sGn34nRFafHdSltPWK', 'Sarah', 'Mitchell', 'engineer', 'Process Engineering', true)
            ON CONFLICT (email) DO UPDATE
            SET role = 'engineer',
                first_name = COALESCE(users.first_name, 'Sarah'),
                last_name = COALESCE(users.last_name, 'Mitchell'),
                department = 'Process Engineering';
            """
        )
    )
    conn.execute(
        text(
            """
            UPDATE users
            SET role = 'technician',
                department = 'SMT Line 2 - Dispensing'
            WHERE email = 'jaynetan@gmail.com'
            """
        )
    )


def downgrade() -> None:
    op.drop_column("users", "last_login")
    op.drop_column("users", "created_at")
    op.drop_column("users", "department")
    op.drop_column("users", "role")
