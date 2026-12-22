# Qərar jurnalı

| Qərar | Alternativ | Səbəb |
|---|---|---|
| Bir fakt bir qeydiyyatdır | Ay və filial üzrə əvvəlcədən cəmləmək | Hadisə səviyyəsi kurs sıralamasını və qeydiyyat günündə qüvvədə olan tələbə versiyasını saxlayır. |
| Tələbənin hər versiyası üçün student_key | person_id-ni əsas açar etmək | 627 nömrəli tələbənin üç sətri eyni biznes açarını daşıyır. Surroqat açar faktı onlardan birinə bağlayır. |
| Filial və plan üçün SCD 2 | SCD 1 ilə üzərinə yazmaq | Əvvəlki filiallara aid gəliri qoruyur. Cari versiyaya keçməklə SCD 1 görünüşünü də almaq olur. |
| Başlanğıcı daxil, sonu xaric tarix intervalı | Hər iki sərhədi daxil etmək | Dəyişiklik günündə bir qeydiyyatın iki dəfə sayılmasının qarşısını alır. |
| DENSE_RANK və SUM(quantity) | ROW_NUMBER və ya RANK | Eyni miqdara eyni yer verilir və mövqelər buraxılmır. Dəqiq üç sətir tələbi olsaydı, əlavə item_id sırası ilə ROW_NUMBER seçilərdi. |
| Pul üçün DECIMAL | DOUBLE | Qiyməti iki onluq mərtəbədə dəqiq saxlayır. |
