# Onlayn kurs · Ulduz sxemi və analitik SQL

**Mirzə İmanov · M656a · 2026201139**

25 000 qeydiyyat, 800 tələbə, 300 kurs, 3 filial. DuckDB və SQLAlchemy ilə qurulan model tələbənin filial tarixçəsini saxlayır.

[Hesabat](REPORT.md) · [Ulduz sxemi](SCHEMA.md) · [DDL](schema.sql) · [SQL sorğuları](queries/) · [Nəticələr](results/) · [Qərarlar](DECISIONS.md) · [AI istifadəsi](AI_USAGE.md)

## İcra

Mac-da Python 3.12 tövsiyə olunur. Layihənin kök qovluğunda `bash run.command` əmrini icra edin. Alternativ olaraq Python mühitində aşağıdakı əmrlərdən istifadə edin.

```bash
python -m pip install -r requirements.txt
python run.py
python check.py
```

run.py generatoru 2026201139 ilə çağırır, dörd CSV-ni və yerli bazanı yenidən qurur, nəticələri results/ və REPORT.md fayllarına yazır. check.py ilkin CSV-lərdən filial yekunlarını ayrıca hesablayır. Hər icrada vaxt ölçmələri dəyişə bilər. Giriş CSV-ləri və baza repoya daxil edilməyib.

## Müdafiə üçün məşq

- 05b-də DENSE_RANK əvəzinə RANK yazın. Yanvarda iki kurs ikinci yeri bölüşdüyünə görə növbəti yer 4 olacaq.
- 05c-də LAG(revenue, 2) iki ay əvvəlki nəticəni gətirir. Birinci və ikinci ayın müqayisə bazası olmayacaq.
- 627 nömrəli tələbənin 1 iyul qeydiyyatı Xətaiyə, 1 oktyabr qeydiyyatı Yasamala aid olur. Son sərhədi daxil etmək iki versiyanın bir fakta bağlanmasına səbəb ola bilər.
