-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.PAYMENT
(
    PaymentID      VARCHAR(10)   NOT NULL,
    EncounterID    VARCHAR(10)   NOT NULL,                        -- BR-22
    ClaimID        VARCHAR(10)   NULL,                            -- BR-92
    StatementID    VARCHAR(10)   NULL,                            -- BR-93
    PaymentDate    DATE          NOT NULL,
    PaymentSource  VARCHAR(10)   NOT NULL,
    PaymentMethod  VARCHAR(20)   NOT NULL,
    Amount         DECIMAL(10,2) NOT NULL,
    EmployeeID     VARCHAR(10)   NOT NULL,                        -- BR-23
    CONSTRAINT PK_PAYMENT PRIMARY KEY (PaymentID),
    CONSTRAINT FK_PAYMENT_ENCOUNTER FOREIGN KEY (EncounterID) REFERENCES dbo.ENCOUNTER (EncounterID),
    CONSTRAINT FK_PAYMENT_CLAIM FOREIGN KEY (ClaimID) REFERENCES dbo.CLAIM (ClaimID),
    CONSTRAINT FK_PAYMENT_PATIENT_STATEMENT FOREIGN KEY (StatementID) REFERENCES dbo.PATIENT_STATEMENT (StatementID),
    CONSTRAINT FK_PAYMENT_EMPLOYEE FOREIGN KEY (EmployeeID) REFERENCES dbo.EMPLOYEE (EmployeeID),
    CONSTRAINT CK_PAYMENT_Amount CHECK (Amount > 0),                                                                 -- BR-38
    CONSTRAINT CK_PAYMENT_Date CHECK (PaymentDate <= CAST(GETDATE() AS DATE)),
    CONSTRAINT CK_PAYMENT_Source CHECK (
        (PaymentSource = 'Insurance' AND ClaimID IS NOT NULL AND StatementID IS NULL) OR
        (PaymentSource = 'Patient' AND ClaimID IS NULL)),
    CONSTRAINT CK_PAYMENT_Method CHECK (PaymentMethod IN ('Card','HSA/FSA Card','Cash','Check','Online','EFT'))       -- BR-94
);
