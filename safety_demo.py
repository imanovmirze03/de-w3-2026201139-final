"""The intentionally unsafe example is isolated from the warehouse and accepts no outside input."""
import duckdb


def test_local():
    with duckdb.connect(":memory:") as demo:
        demo.execute("CREATE TABLE dim_branch(branch_name VARCHAR)")
        demo.executemany("INSERT INTO dim_branch VALUES (?)", [("Yasamal",), ("Binəqədi",), ("Xətai",)])
        probe = "Yasamal' OR '1'='1"
        # Deliberate negative test on three synthetic rows only.
        wrong = demo.execute("SELECT branch_name FROM dim_branch WHERE branch_name = '" + probe + "'").fetchall()
        safe = demo.execute("SELECT branch_name FROM dim_branch WHERE branch_name = ?", (probe,)).fetchall()
        assert len(wrong) == 3 and not safe
        return len(wrong), len(safe)


def search_branch(run, name):
    from pathlib import Path
    return run(Path("queries/06_branch.sql").read_text(), (name,)).fetchall()
