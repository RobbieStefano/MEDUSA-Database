-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.INSURANCE_PLAN
(
    PlanID            VARCHAR(10)   NOT NULL,
    PayerID           VARCHAR(10)   NOT NULL,                     -- BR-77
    PlanName          VARCHAR(60)   NOT NULL,
    PlanType          VARCHAR(30)   NOT NULL,
    PrimaryCareCopay  DECIMAL(10,2) NOT NULL,
    AnnualDeductible  DECIMAL(10,2) NOT NULL,
    CoinsuranceRate   DECIMAL(4,3)  NOT NULL,
    CONSTRAINT PK_INSURANCE_PLAN PRIMARY KEY (PlanID),
    CONSTRAINT FK_INSURANCE_PLAN_PAYER FOREIGN KEY (PayerID) REFERENCES dbo.PAYER (PayerID),
    CONSTRAINT CK_INSURANCE_PLAN_Amounts CHECK (PrimaryCareCopay >= 0 AND AnnualDeductible >= 0),      -- BR-78
    CONSTRAINT CK_INSURANCE_PLAN_Coinsurance CHECK (CoinsuranceRate BETWEEN 0 AND 1)
);
