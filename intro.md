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
