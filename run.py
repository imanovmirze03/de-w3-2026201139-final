from pathlib import Path
from time import perf_counter_ns
from statistics import median
import sys
import subprocess
from load import load, connection, SID
from safety_demo import search_branch, test_local

out = Path("results")
out.mkdir(exist_ok=True)
subprocess.run([sys.executable, "gen_w3.py", str(SID)], check=True)
queries = {p.stem: p.read_text().strip() for p in sorted(Path("queries").glob("05[a-e]*.sql"))}
queries["04_versions"] = Path("queries/04_versions.sql").read_text().strip()


def render(headers, rows):
    def line(values):
        return "| " + " | ".join("NULL" if x is None else str(x) for x in values) + " |"
    return "\n".join([line(headers), line(["---"] * len(headers))] + [line(row) for row in rows])


def measure(sql):
    run(sql).fetchall()
    times = []
    for _ in range(11):
        start = perf_counter_ns()
        run(sql).fetchall()
        times.append((perf_counter_ns() - start) / 1e6)
    return median(times)


def explain(sql, filename):
    plan = run("EXPLAIN ANALYZE " + sql).fetchone()[1]
    (out / filename).write_text(plan, encoding="utf-8")
    return "Index Scan" if "Index Scan" in plan else "Sequential Scan" if "Sequential Scan" in plan else "plana bax"


with connection("--native" in sys.argv) as run:
    load(run)
    counts = run("""SELECT 'dim_student',count(*) FROM dim_student UNION ALL
        SELECT 'dim_course',count(*) FROM dim_course UNION ALL
        SELECT 'dim_date',count(*) FROM dim_date UNION ALL
        SELECT 'dim_branch',count(*) FROM dim_branch UNION ALL
        SELECT 'fact_registration',count(*) FROM fact_registration""").fetchall()
    assert dict(counts) == dict(dim_student=862, dim_course=300, dim_date=332,
                               dim_branch=3, fact_registration=25000)
    total = run("SELECT sum(revenue) FROM fact_registration").fetchone()[0]
    print("ID", SID, counts, "Gəlir", total)
    reports = []
    results = {}
    for key, sql in queries.items():
        result = run(sql)
        cols = list(result.keys()) if hasattr(result, "keys") else [c[0] for c in result.description]
        rows = result.fetchall()
        results[key] = rows
        table = render(cols, rows)
        (out / (key + ".md")).write_text(table + "\n")
        print(key, len(rows), rows[:3])
        preview = render(cols, rows[:5]) if rows else "0 sətir. 300 kursun hamısı istifadə olunub."
        reports.append(f"### [{key}](queries/{key}.sql) · {len(rows)} sətir\n\n```sql\n{sql}\n```\n\n{preview}\n")
    assert sum(r[2] for r in results["05a_monthly"]) == 25000
    assert sum(r[3] for r in results["05a_monthly"]) == total
    assert sum(r[1] for r in results["05e_scd"]) == sum(r[2] for r in results["05e_scd"]) == total
    assert not results["05d_unused"]
    assert [r[0] for r in results["04_versions"]] == [627]*3
    before = {k: measure(sql) for k,sql in queries.items() if k.startswith("05")}
    slow = max(before, key=before.get)
    sql = queries[slow]
    scan1 = explain(sql, "before.txt")
    index = Path("queries/05f_index.sql").read_text().strip()
    run(index)
    after = measure(sql)
    scan2 = explain(sql, "after.txt")
    assert run(sql).fetchall() == results[slow]
    print("Median ms", before, "İndeksdən sonra", slow, after, scan1, scan2)
    assert search_branch(run, "Yasamal") == [("Yasamal",)]
    assert not search_branch(run, "Yasamal' OR '1'='1")
    unsafe, safe = test_local()
    print("Lokal test", unsafe, safe)
    engine = "DuckDB Python" if "--native" in sys.argv else "SQLAlchemy + DuckDB"
    timings = render(["Sorğu", "Median (ms)"], [(k, round(v,4)) for k,v in before.items()])
    report = Path("intro.md").read_text() + f"""

## Yükləmə · {engine}

{render(["Cədvəl", "Sətir"], counts)}

Ümumi gəlir **{total}** pul vahididir. Mənbədə valyuta göstərilmir.

## Sorğular və ilk sətirlər

""" + "\n".join(reports) + f"""
## 5f · İndeks sınağı

Bir isinmə icrasından sonra hər sorğu üçün 11 tam icranın medianını ölçdüm.
Nəticələrin Python-a ötürülməsi müddətə daxildir. DuckDB bir axınla işlədi.

{timings}

Ən uzun median **{slow}** sorğusuna aiddir. Eyni SQL-i dəyişmədən indeksdən
[əvvəl](results/before.txt) və [sonra](results/after.txt) EXPLAIN ANALYZE ilə yoxladım.

```sql
EXPLAIN ANALYZE {sql}
{index}
EXPLAIN ANALYZE {sql}
```

| Vəziyyət | Median (ms) | Oxuma |
|---|---:|---|
| Əvvəl | {before[slow]:.4f} | {scan1} |
| Sonra | {after:.4f} | {scan2} |

Nəticələr eynidir. Tarix açarı üzrə indeks seçilmiş bir tarix üçün yararlı ola bilər.
Bu sorğular bütün dövrü əhatə edir. Kiçik vaxt fərqi indeksin səmərəsini təkbaşına
sübut etmir. EXPLAIN ANALYZE ayrıca bir icranı göstərir.

## 6 · Parametrli axtarış

[safety_demo.py](safety_demo.py) ayrıca yaddaş bazasında üç filial ilə işləyir.
Eyni sınaq girişi sətir birləşdirmə ilə {unsafe}, parametr bağlandıqda {safe} sətir qaytardı.
Parametr girişin bütöv mətn kimi müqayisə edilməsini təmin edir. Əsas bazada
[filial sorğusu](queries/06_branch.sql) yalnız parametr alır. Yasamal üçün 1 uyğunluq alındı.
"""
Path("REPORT.md").write_text(report, encoding="utf-8")
print("REPORT.md hazırdır", SID)
