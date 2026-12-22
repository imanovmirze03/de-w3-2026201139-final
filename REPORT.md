# Həftə 3 · Onlayn kurs qeydiyyatları

**Mirzə İmanov · 2026201139 · M656a · AzTU**

## Proses və dənəvərlik

Platformada 800 tələbə Yasamal, Binəqədi və Xətai filiallarında 300 kursa qeydiyyatdan keçir.
Hər qeydiyyatda kurs, tarix, əməliyyat filialı və miqdar saxlanılır.
Gəlir kursun vahid qiyməti ilə qeydiyyat miqdarının hasilidir.
Tələbənin planı və aid olduğu filial zamanla dəyişə bilər.

**Bir fakt sətri bir event_id ilə müəyyən olunan bir tələbənin bir kurs üzrə bir qeydiyyat hadisəsidir.**

## Nəticələrin izahı

- 2026-01-01 ilə 2026-11-28 arasındakı təqvimdə hadisə olmayan günlər də var. Noyabr ayı yalnız 28-nə qədərdir.
- 69 dəyişiklik sətrindən 7-si əvvəlki vəziyyəti təkrarlayır. 62 real dəyişiklik 800 ilkin versiyanı 862-yə çatdırır. 627 nömrəli tələbə 1 iyulda Binəqədidən Xətaiyə, 1 oktyabrda Yasamala keçib. Dəyişiklik günü yeni versiya qüvvədədir.
- Aylıq əməliyyat göstəriciləri hadisənin filialına aiddir. Binəqədidə gəlir yanvarla müqayisədə fevralda 16% artıb. İlk ay üçün müqayisə bazası olmadığından nəticə NULL-dır.
- Top-3 satılan vahidlərin cəminə görədir. Yanvarda 213 və 216 nömrəli kurslar 41 vahidlə ikinci yeri bölüşür. DENSE_RANK növbəti mövqeni 3 saxlayır. Ona görə 11 ay üzrə 46 sətir alınıb.
- SCD müqayisəsi tələbənin filialına əsaslanır. Cari filiala keçid Yasamala 5 420,13 əlavə edir, Binəqədidən 4 652,82, Xətaidən 767,31 çıxır. Fərqlər cəmi sıfırdır. Tarixi fəaliyyət üçün SCD 2, cari portfel üçün SCD 1 bölgüsü uyğundur.

## Sınanmış üsullar

1. DuckDB range son sərhədi daxil etmədiyi üçün son günə bir gün artırmaqla bütün təqvimi bir INSERT ilə yaratmaq olur.
2. QUALIFY pəncərə funksiyasının hesabladığı sıralamanı ayrıca xarici SELECT yazmadan filtrləyir.

[Sxem](SCHEMA.md) · [Qərarlar](DECISIONS.md) · [Tam nəticələr](results/)


## Yükləmə · SQLAlchemy + DuckDB

| Cədvəl | Sətir |
| --- | --- |
| dim_student | 862 |
| dim_course | 300 |
| dim_date | 332 |
| dim_branch | 3 |
| fact_registration | 25000 |

Ümumi gəlir **1329494.68** pul vahididir. Mənbədə valyuta göstərilmir.

## Sorğular və ilk sətirlər

### [05a_monthly](queries/05a_monthly.sql) · 33 sətir

```sql
WITH monthly AS (
    SELECT f.branch_key, d.month_start, count(*) AS events, sum(f.revenue) AS revenue
    FROM fact_registration f JOIN dim_date d USING (date_key)
    GROUP BY f.branch_key, d.month_start
)
SELECT b.branch_name, m.month_start, m.events, m.revenue
FROM monthly m JOIN dim_branch b USING (branch_key)
ORDER BY b.branch_name, m.month_start;
```

| branch_name | month_start | events | revenue |
| --- | --- | --- | --- |
| Binəqədi | 2026-01-01 | 729 | 38756.83 |
| Binəqədi | 2026-02-01 | 810 | 44957.91 |
| Binəqədi | 2026-03-01 | 780 | 40745.71 |
| Binəqədi | 2026-04-01 | 737 | 37734.87 |
| Binəqədi | 2026-05-01 | 757 | 39802.11 |

### [05b_top3](queries/05b_top3.sql) · 46 sətir

```sql
WITH sales AS (
    SELECT d.month_start, f.course_key, sum(f.quantity) AS units,
           sum(f.revenue) AS revenue
    FROM fact_registration f JOIN dim_date d USING (date_key)
    GROUP BY d.month_start, f.course_key
)
SELECT s.month_start, c.item_id, c.title, s.units, s.revenue,
       dense_rank() OVER (PARTITION BY s.month_start ORDER BY s.units DESC) AS position_no
FROM sales s JOIN dim_course c USING (course_key)
QUALIFY position_no <= 3
ORDER BY s.month_start, position_no, c.item_id;
```

| month_start | item_id | title | units | revenue | position_no |
| --- | --- | --- | --- | --- | --- |
| 2026-01-01 | 130 | kurs_130 | 42 | 365.82 | 1 |
| 2026-01-01 | 213 | kurs_213 | 41 | 1452.22 | 2 |
| 2026-01-01 | 216 | kurs_216 | 41 | 1285.76 | 2 |
| 2026-01-01 | 147 | kurs_147 | 40 | 1341.20 | 3 |
| 2026-02-01 | 275 | kurs_275 | 45 | 1721.25 | 1 |

### [05c_growth](queries/05c_growth.sql) · 33 sətir

```sql
WITH monthly AS (
    SELECT b.branch_name, d.month_start, sum(f.revenue) AS revenue, count(*) AS events
    FROM fact_registration f JOIN dim_date d USING (date_key)
    JOIN dim_branch b USING (branch_key)
    GROUP BY b.branch_name, d.month_start
), previous AS (
    SELECT *, lag(revenue) OVER w AS prior_revenue, lag(events) OVER w AS prior_events
    FROM monthly WINDOW w AS (PARTITION BY branch_name ORDER BY month_start)
)
SELECT branch_name, month_start, revenue, prior_revenue,
       round(100.0 * (revenue - prior_revenue) / nullif(prior_revenue, 0), 2) AS revenue_pct,
       events, round(100.0 * (events - prior_events) / nullif(prior_events, 0), 2) AS events_pct
FROM previous ORDER BY branch_name, month_start;
```

| branch_name | month_start | revenue | prior_revenue | revenue_pct | events | events_pct |
| --- | --- | --- | --- | --- | --- | --- |
| Binəqədi | 2026-01-01 | 38756.83 | NULL | NULL | 729 | NULL |
| Binəqədi | 2026-02-01 | 44957.91 | 38756.83 | 16.0 | 810 | 11.11 |
| Binəqədi | 2026-03-01 | 40745.71 | 44957.91 | -9.37 | 780 | -3.7 |
| Binəqədi | 2026-04-01 | 37734.87 | 40745.71 | -7.39 | 737 | -5.51 |
| Binəqədi | 2026-05-01 | 39802.11 | 37734.87 | 5.48 | 757 | 2.71 |

### [05d_unused](queries/05d_unused.sql) · 0 sətir

```sql
SELECT c.item_id, c.title
FROM dim_course c
ANTI JOIN fact_registration f ON c.course_key = f.course_key
ORDER BY c.item_id;
```

0 sətir. 300 kursun hamısı istifadə olunub.

### [05e_scd](queries/05e_scd.sql) · 3 sətir

```sql
WITH history AS (
    SELECT s.branch, sum(f.revenue) AS scd2
    FROM fact_registration f JOIN dim_student s USING (student_key)
    GROUP BY s.branch
), today AS (
    SELECT cur.branch, sum(f.revenue) AS scd1
    FROM fact_registration f JOIN dim_student old USING (student_key)
    JOIN dim_student cur ON cur.person_id = old.person_id AND cur.is_current
    GROUP BY cur.branch
)
SELECT coalesce(h.branch, t.branch) AS branch, coalesce(scd2,0) AS historical,
       coalesce(scd1,0) AS current_branch, coalesce(scd1,0) - coalesce(scd2,0) AS delta
FROM history h FULL JOIN today t USING (branch)
ORDER BY branch;
```

| branch | historical | current_branch | delta |
| --- | --- | --- | --- |
| Binəqədi | 421589.27 | 416936.45 | -4652.82 |
| Xətai | 469255.00 | 468487.69 | -767.31 |
| Yasamal | 438650.41 | 444070.54 | 5420.13 |

### [04_versions](queries/04_versions.sql) · 3 sətir

```sql
WITH most_changes AS (
    SELECT person_id, count(*) - 1 AS changes_count
    FROM dim_student GROUP BY person_id
    QUALIFY dense_rank() OVER (ORDER BY count(*) DESC) = 1
)
SELECT s.person_id, s.student_key, s.name, s.branch, s.plan, s.valid_from,
       s.valid_to, s.is_current, m.changes_count
FROM dim_student s JOIN most_changes m USING (person_id)
ORDER BY s.person_id, s.valid_from;
```

| person_id | student_key | name | branch | plan | valid_from | valid_to | is_current | changes_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 627 | 674 | tələbə_627 | Binəqədi | premium | 2026-01-01 | 2026-07-01 | False | 2 |
| 627 | 675 | tələbə_627 | Xətai | standart | 2026-07-01 | 2026-10-01 | False | 2 |
| 627 | 676 | tələbə_627 | Yasamal | premium | 2026-10-01 | NULL | True | 2 |

## 5f · İndeks sınağı

Bir isinmə icrasından sonra hər sorğu üçün 11 tam icranın medianını ölçdüm.
Nəticələrin Python-a ötürülməsi müddətə daxildir. DuckDB bir axınla işlədi.

| Sorğu | Median (ms) |
| --- | --- |
| 05a_monthly | 1.024 |
| 05b_top3 | 2.2027 |
| 05c_growth | 1.61 |
| 05d_unused | 0.6154 |
| 05e_scd | 2.5908 |

Ən uzun median **05e_scd** sorğusuna aiddir. Eyni SQL-i dəyişmədən indeksdən
[əvvəl](results/before.txt) və [sonra](results/after.txt) EXPLAIN ANALYZE ilə yoxladım.

```sql
EXPLAIN ANALYZE WITH history AS (
    SELECT s.branch, sum(f.revenue) AS scd2
    FROM fact_registration f JOIN dim_student s USING (student_key)
    GROUP BY s.branch
), today AS (
    SELECT cur.branch, sum(f.revenue) AS scd1
    FROM fact_registration f JOIN dim_student old USING (student_key)
    JOIN dim_student cur ON cur.person_id = old.person_id AND cur.is_current
    GROUP BY cur.branch
)
SELECT coalesce(h.branch, t.branch) AS branch, coalesce(scd2,0) AS historical,
       coalesce(scd1,0) AS current_branch, coalesce(scd1,0) - coalesce(scd2,0) AS delta
FROM history h FULL JOIN today t USING (branch)
ORDER BY branch;
CREATE INDEX idx_registration_date ON fact_registration(date_key);
EXPLAIN ANALYZE WITH history AS (
    SELECT s.branch, sum(f.revenue) AS scd2
    FROM fact_registration f JOIN dim_student s USING (student_key)
    GROUP BY s.branch
), today AS (
    SELECT cur.branch, sum(f.revenue) AS scd1
    FROM fact_registration f JOIN dim_student old USING (student_key)
    JOIN dim_student cur ON cur.person_id = old.person_id AND cur.is_current
    GROUP BY cur.branch
)
SELECT coalesce(h.branch, t.branch) AS branch, coalesce(scd2,0) AS historical,
       coalesce(scd1,0) AS current_branch, coalesce(scd1,0) - coalesce(scd2,0) AS delta
FROM history h FULL JOIN today t USING (branch)
ORDER BY branch;
```

| Vəziyyət | Median (ms) | Oxuma |
|---|---:|---|
| Əvvəl | 2.5908 | Sequential Scan |
| Sonra | 2.3740 | Sequential Scan |

Nəticələr eynidir. Tarix açarı üzrə indeks seçilmiş bir tarix üçün yararlı ola bilər.
Bu sorğular bütün dövrü əhatə edir. Kiçik vaxt fərqi indeksin səmərəsini təkbaşına
sübut etmir. EXPLAIN ANALYZE ayrıca bir icranı göstərir.

## 6 · Parametrli axtarış

[safety_demo.py](safety_demo.py) ayrıca yaddaş bazasında üç filial ilə işləyir.
Eyni sınaq girişi sətir birləşdirmə ilə 3, parametr bağlandıqda 0 sətir qaytardı.
Parametr girişin bütöv mətn kimi müqayisə edilməsini təmin edir. Əsas bazada
[filial sorğusu](queries/06_branch.sql) yalnız parametr alır. Yasamal üçün 1 uyğunluq alındı.
