"""Seed Demo Users into PostgreSQL Database."""
from __future__ import annotations
import psycopg
from app.core.config import get_database_url
from app.core.security import get_password_hash

def seed_users():
    url = get_database_url()
    # psycopg expects standard postgresql://
    if url.startswith("postgresql+psycopg://"):
        url = "postgresql://" + url[len("postgresql+psycopg://"):]

    password_hash = get_password_hash("password")
    password123_hash = get_password_hash("password123")

    users = [
        ('usr-admin-01', 'admin@example.com', password_hash, 'System', 'Admin', 'admin', 'Executive & Operations Oversight', True),
        ('usr-tech-01', 'tech@example.com', password_hash, 'Alex', 'Chen', 'technician', 'SMT Line 1 - Dispensing', True),
        ('usr-viewer-01', 'viewer@example.com', password_hash, 'Marcus', 'Vance', 'viewer', 'Quality Audit & Compliance', True),
        ('usr-engineer-01', 'sarah.mitchell@example.com', password123_hash, 'Sarah', 'Mitchell', 'engineer', 'Process Engineering', True),
    ]

    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            for uid, email, hpwd, fn, ln, role, dept, active in users:
                cur.execute("""
                    INSERT INTO users (id, email, hashed_password, first_name, last_name, role, department, is_active)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (email) DO UPDATE
                    SET hashed_password = EXCLUDED.hashed_password,
                        role = EXCLUDED.role,
                        first_name = EXCLUDED.first_name,
                        last_name = EXCLUDED.last_name,
                        department = EXCLUDED.department,
                        is_active = EXCLUDED.is_active;
                """, (uid, email, hpwd, fn, ln, role, dept, active))

            # Also ensure admin@gmail.com has admin role if present
            cur.execute("UPDATE users SET role = 'admin' WHERE email = 'admin@gmail.com';")
            conn.commit()

            cur.execute("SELECT email, role, is_active FROM users;")
            print("Current users in database:")
            for row in cur.fetchall():
                print(f"  - {row[0]}: role={row[1]}, active={row[2]}")

if __name__ == "__main__":
    seed_users()
