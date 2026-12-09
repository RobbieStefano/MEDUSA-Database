-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.PROCEDURE_CODE
(
    CPTCode         VARCHAR(10)   NOT NULL,
    Description     VARCHAR(100)  NOT NULL,
    Category        VARCHAR(30)   NOT NULL,
    StandardFee     DECIMAL(10,2) NOT NULL,
    CONSTRAINT PK_PROCEDURE_CODE PRIMARY KEY (CPTCode),
    CONSTRAINT CK_PROCEDURE_CODE_StandardFee CHECK (StandardFee >= 0)          -- BR-56
);
