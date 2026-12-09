-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.PAYER
(
    PayerID         VARCHAR(10)   NOT NULL,
    PayerName       VARCHAR(50)   NOT NULL,
    PayerType       VARCHAR(40)   NOT NULL,
    ClaimsPhone     VARCHAR(20)   NULL,
    CONSTRAINT PK_PAYER PRIMARY KEY (PayerID)
);
