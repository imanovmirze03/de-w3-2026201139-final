CREATE TABLE dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE UNIQUE NOT NULL,
    month_start DATE NOT NULL,
    year_no INTEGER NOT NULL,
    month_no INTEGER NOT NULL CHECK (month_no BETWEEN 1 AND 12)
);
CREATE TABLE dim_branch (
    branch_key INTEGER PRIMARY KEY,
    branch_name VARCHAR NOT NULL UNIQUE
);
CREATE TABLE dim_course (
    course_key INTEGER PRIMARY KEY,
    item_id INTEGER NOT NULL UNIQUE,
    title VARCHAR NOT NULL,
    category VARCHAR NOT NULL,
    price DECIMAL(10,2) NOT NULL CHECK (price > 0)
);
CREATE TABLE dim_student (
    student_key INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL,
    name VARCHAR NOT NULL,
    branch VARCHAR NOT NULL,
    plan VARCHAR NOT NULL CHECK (plan IN ('standart','premium')),
    valid_from DATE NOT NULL,
    valid_to DATE,
    is_current BOOLEAN NOT NULL,
    UNIQUE(person_id, valid_from),
    CHECK (valid_to IS NULL OR valid_from < valid_to),
    CHECK (is_current = (valid_to IS NULL))
);
CREATE TABLE fact_registration (
    event_id INTEGER PRIMARY KEY,
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    branch_key INTEGER NOT NULL REFERENCES dim_branch(branch_key),
    course_key INTEGER NOT NULL REFERENCES dim_course(course_key),
    student_key INTEGER NOT NULL REFERENCES dim_student(student_key),
    quantity INTEGER NOT NULL CHECK (quantity BETWEEN 1 AND 4),
    revenue DECIMAL(12,2) NOT NULL CHECK (revenue > 0)
);
