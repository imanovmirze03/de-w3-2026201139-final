"""Load a new DuckDB database. Run from the project directory."""
from pathlib import Path
from contextlib import contextmanager

SID = 2026201139
DATA = {t: f"onlayn_kurs_{t}_{SID}.csv" for t in ("people","items","events","changes")}


@contextmanager
def connection(native=False):
    # Native mode is an independent cross-check. SQLAlchemy is the default.
    if native:
        import duckdb
        with duckdb.connect() as db:
            yield lambda sql, params=(): db.execute(sql, params)
    else:
        from sqlalchemy import create_engine
        import tempfile
        with tempfile.TemporaryDirectory(dir=".") as tmp:
            path = Path(tmp).resolve() / "w3.duckdb"
            engine = create_engine(f"duckdb:///{path}")
            try:
                with engine.begin() as conn:
                    yield lambda sql, params=(): conn.exec_driver_sql(sql, params)
            finally:
                engine.dispose()
            path.replace(f"w3_{SID}.duckdb")


def script(run, filename):
    for sql in Path(filename).read_text().split(";"):
        if sql.strip():
            run(sql)


def load(run):
    run("SET threads = 1")
    script(run, "schema.sql")
    run("CREATE TEMP TABLE people AS SELECT * FROM read_csv_auto(?)", (DATA["people"],))
    run("CREATE TEMP TABLE items AS SELECT * FROM read_csv_auto(?)", (DATA["items"],))
    run("CREATE TEMP TABLE events AS SELECT * FROM read_csv_auto(?)", (DATA["events"],))
    run("CREATE TEMP TABLE changes AS SELECT * FROM read_csv_auto(?)", (DATA["changes"],))
    lo, hi = run("SELECT min(event_date), max(event_date) FROM events").fetchone()
    run("""INSERT INTO dim_date
        SELECT strftime(d, '%Y%m%d')::INTEGER, d::DATE,
               date_trunc('month', d)::DATE, year(d), month(d)
        FROM range(CAST(? AS DATE), CAST(? AS DATE) + INTERVAL 1 DAY,
                   INTERVAL 1 DAY) AS cal(d)""", (lo, hi))
    run("""INSERT INTO dim_course SELECT row_number() OVER (ORDER BY item_id),
        item_id, title, category, price FROM items""")
    run("""INSERT INTO dim_branch SELECT row_number() OVER (ORDER BY branch), branch
        FROM (SELECT DISTINCT branch FROM events)""")
    script(run, "scd2.sql")
    run("""INSERT INTO fact_registration
        SELECT e.event_id, d.date_key, b.branch_key, c.course_key, s.student_key,
               e.quantity, e.quantity * c.price
        FROM events e
        JOIN dim_date d ON d.full_date = e.event_date
        JOIN dim_branch b ON b.branch_name = e.branch
        JOIN dim_course c ON c.item_id = e.item_id
        JOIN dim_student s ON s.person_id = e.person_id
          AND e.event_date >= s.valid_from
          AND (s.valid_to IS NULL OR e.event_date < s.valid_to)""")
    assert run("SELECT count(*) FROM fact_registration").fetchone()[0] == 25000
    assert run("""SELECT count(*) FROM (SELECT person_id FROM dim_student
        GROUP BY person_id HAVING count(*) FILTER (WHERE is_current) <> 1)""").fetchone()[0] == 0
