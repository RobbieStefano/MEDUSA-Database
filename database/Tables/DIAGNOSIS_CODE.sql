-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.DIAGNOSIS_CODE
(
    ICD10Code       VARCHAR(10)   NOT NULL,
    Description     VARCHAR(100)  NOT NULL,
    Category        VARCHAR(20)   NOT NULL,
    IsChronic       CHAR(1)       NOT NULL,
    CONSTRAINT PK_DIAGNOSIS_CODE PRIMARY KEY (ICD10Code),
    CONSTRAINT CK_DIAGNOSIS_CODE_Category CHECK (Category IN ('Preventive','Chronic','Acute','Procedural')),
    CONSTRAINT CK_DIAGNOSIS_CODE_IsChronic CHECK (IsChronic IN ('Y','N'))      -- BR-50
);
