import os
import mysql.connector
import config
# environment varibles improve security as pass can be changed in source code
DB_HOST = os.environ.get("AMS_DB_HOST", "localhost")
DB_PORT = int(os.environ.get("AMS_DB_PORT", "3306"))
DB_USER = os.environ.get("AMS_DB_USER", "ams_user")
DB_PASSWORD = os.environ.get("AMS_DB_PASSWORD", "ams_pass123")
DB_NAME = os.environ.get("AMS_DB_NAME", "ams_asset_db")

TEST_DB_NAME = os.environ.get("AMS_TEST_DB_NAME", "ams_asset_db_test")
_SCHEMA_PATH = config.BASE_DIR / "schema.sql"
_TABLES_CHILD_TO_PARENT = [
    "service_requests",
    "asset_requests",
    "asset_allocations",
    "assets",
    "categories",
    "users",
]
# loads all create table
def _load_schema_statements():
    sql_text = _SCHEMA_PATH.read_text(encoding="utf-8")
    lines = [ln for ln in sql_text.splitlines() if not ln.strip().startswith("--")]
    cleaned_sql = "\n".join(lines)
    return [s.strip() for s in cleaned_sql.split(";") if s.strip()]

def _ensure_database_exists() -> None:
    conn = mysql.connector.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASSWORD,
    )
    try:
        cursor = conn.cursor()
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4"
        )
        conn.commit()
        cursor.close()
    finally:
        conn.close()

def get_connection():
    _ensure_database_exists()
    return mysql.connector.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASSWORD, database=DB_NAME,
    )

_COLUMN_MIGRATIONS = [
    ("assets", "category_id",
     "ALTER TABLE assets ADD COLUMN category_id INT NULL, "
     "ADD CONSTRAINT fk_assets_category FOREIGN KEY (category_id) REFERENCES categories (id)"),
]
# migration - updating existing db structure without losing data
def _run_migrations(cursor) -> None:
    for table, column, alter_sql in _COLUMN_MIGRATIONS:
        cursor.execute(
            "SELECT COUNT(*) FROM information_schema.COLUMNS "
            "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s AND COLUMN_NAME = %s",
            (DB_NAME, table, column),
        )
        (count,) = cursor.fetchone()
        if count == 0:
            cursor.execute(alter_sql)

def init_db() -> None:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        
        for statement in _load_schema_statements():
            cursor.execute(statement)
        _run_migrations(cursor)
        conn.commit()
        cursor.close()
    finally:
        conn.close()

def reset_db() -> None:
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        for table in _TABLES_CHILD_TO_PARENT:
            cursor.execute(f"DROP TABLE IF EXISTS {table}")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        conn.commit()
        cursor.close()
    finally:
        conn.close()
    init_db()

def fetch_one(sql: str, params: tuple = ()):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        row = cursor.fetchone()
        cursor.close()
        return row
    finally:
        conn.close()


def fetch_all(sql: str, params: tuple = ()):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        cursor.close()
        return rows
    finally:
        conn.close()


def execute(sql: str, params: tuple = ()):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        conn.commit()
        result = (cursor.lastrowid, cursor.rowcount)
        cursor.close()
        return result
    finally:
        conn.close()
