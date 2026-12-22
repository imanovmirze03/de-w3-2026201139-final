# Ulduz sxemi · Onlayn kurs

Mərkəzdə bir qeydiyyat faktı, ətrafında dörd ölçü var. Hər xətt bir ölçü sətrindən bir neçə fakt sətrinə gedir.

```mermaid
erDiagram
    dim_student ||--o{ fact_registration : student_key
    dim_course ||--o{ fact_registration : course_key
    dim_date ||--o{ fact_registration : date_key
    dim_branch ||--o{ fact_registration : branch_key
    fact_registration {
        int event_id PK
        int student_key FK
        int course_key FK
        int date_key FK
        int branch_key FK
        int quantity
        decimal revenue
    }
    dim_student {
        int student_key PK
        int person_id
        string name
        string branch
        string plan
        date valid_from
        date valid_to
        boolean is_current
    }
    dim_course {
        int course_key PK
        int item_id UK
        string title
        string category
        decimal price
    }
    dim_date {
        int date_key PK
        date full_date UK
        date month_start
        int year_no
        int month_no
    }
    dim_branch {
        int branch_key PK
        string branch_name UK
    }
```

**PK** əsas açar, **FK** xarici açar, **UK** unikal açardır.
dim_student.branch tələbənin həmin dövrdə aid olduğu filialdır.
dim_branch qeydiyyatın aparıldığı filialı göstərir.
