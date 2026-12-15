"""
One-time (and safe to re-run) database setup. Run from the backend/ folder:

    python -m scripts.setup_database

It uses ADMIN_DATABASE_URL (a superuser/owner) to:
  1. create the app database named in DATABASE_URL (if missing),
  2. create the read-only login role named in DATABASE_URL (or reset its password),
  3. create the sample tables and insert sample data (only if empty),
  4. grant the read-only role SELECT on the approved tables ONLY.

The FastAPI app itself never uses the admin connection: it connects as the
read-only role, so even if a bad query slipped past our validator, PostgreSQL
itself would refuse to change anything.
"""
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, make_url

from app.core.config import BACKEND_DIR, settings

SQL_DIR = BACKEND_DIR / "db"


def quote_ident(name: str) -> str:
    """Safely quote a SQL identifier (database or role name)."""
    return '"' + name.replace('"', '""') + '"'


def quote_literal(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def run_sql_file(conn, path: Path) -> None:
    # exec_driver_sql sends the whole file as-is (psycopg runs multiple statements).
    conn.exec_driver_sql(path.read_text())


def main() -> None:
    if not settings.database_url or not settings.admin_database_url:
        raise SystemExit("Set DATABASE_URL and ADMIN_DATABASE_URL in backend/.env first.")

    app_url: URL = make_url(settings.database_url)
    admin_url: URL = make_url(settings.admin_database_url)
    db_name, ro_user, ro_password = app_url.database, app_url.username, app_url.password
    if not (db_name and ro_user and ro_password):
        raise SystemExit("DATABASE_URL must include user, password and database name.")

    # --- 1 + 2: database and role (needs autocommit: CREATE DATABASE can't run in a transaction)
    admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT")
    with admin_engine.connect() as conn:
        role_exists = conn.execute(text("SELECT 1 FROM pg_roles WHERE rolname = :r"), {"r": ro_user}).scalar()
        verb = "ALTER" if role_exists else "CREATE"
        conn.exec_driver_sql(
            f"{verb} ROLE {quote_ident(ro_user)} WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE "
            f"PASSWORD {quote_literal(ro_password)}"
        )
        print(f"Role {ro_user}: {'password reset' if role_exists else 'created'}")

        db_exists = conn.execute(text("SELECT 1 FROM pg_database WHERE datname = :d"), {"d": db_name}).scalar()
        if not db_exists:
            conn.exec_driver_sql(f"CREATE DATABASE {quote_ident(db_name)}")
            print(f"Database {db_name}: created")
        else:
            print(f"Database {db_name}: already exists")

        # Defence in depth, enforced by PostgreSQL for every session of this role.
        conn.exec_driver_sql(f"ALTER ROLE {quote_ident(ro_user)} SET default_transaction_read_only = on")
        conn.exec_driver_sql(
            f"ALTER ROLE {quote_ident(ro_user)} SET statement_timeout = '{settings.sql_timeout_seconds}s'"
        )
    admin_engine.dispose()

    # --- 3 + 4: tables, data and permissions, inside the new database
    db_engine = create_engine(admin_url.set(database=db_name))
    with db_engine.begin() as conn:  # begin() = one transaction, committed at the end
        run_sql_file(conn, SQL_DIR / "schema.sql")

        if conn.execute(text("SELECT count(*) FROM employees")).scalar() == 0:
            run_sql_file(conn, SQL_DIR / "seed.sql")
            print("Sample data: inserted")
        else:
            print("Sample data: already present, skipped")

        role = quote_ident(ro_user)
        # Only our role may connect to this database (not every user via PUBLIC).
        conn.exec_driver_sql(f"REVOKE ALL ON DATABASE {quote_ident(db_name)} FROM PUBLIC")
        conn.exec_driver_sql(f"GRANT CONNECT ON DATABASE {quote_ident(db_name)} TO {role}")
        conn.exec_driver_sql("REVOKE CREATE ON SCHEMA public FROM PUBLIC")
        conn.exec_driver_sql(f"GRANT USAGE ON SCHEMA public TO {role}")
        # Start from zero, then allow SELECT on the approved tables only.
        conn.exec_driver_sql(f"REVOKE ALL ON ALL TABLES IN SCHEMA public FROM {role}")
        for table in settings.allowed_tables:
            conn.exec_driver_sql(f"GRANT SELECT ON TABLE public.{quote_ident(table)} TO {role}")
        print(f"Permissions: {ro_user} can SELECT from {', '.join(settings.allowed_tables)}")
    db_engine.dispose()

    print("Done.")


if __name__ == "__main__":
    main()
