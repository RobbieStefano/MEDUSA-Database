-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.PATIENT_STATEMENT
(
    StatementID      VARCHAR(10)   NOT NULL,
    EncounterID      VARCHAR(10)   NOT NULL,                      -- BR-90
    StatementDate    DATE          NOT NULL,
    AmountDue        DECIMAL(10,2) NOT NULL,
    DueDate          DATE          NOT NULL,
    StatementStatus  VARCHAR(20)   NOT NULL,
    CONSTRAINT PK_PATIENT_STATEMENT PRIMARY KEY (StatementID),
    CONSTRAINT FK_PATIENT_STATEMENT_ENCOUNTER FOREIGN KEY (EncounterID) REFERENCES dbo.ENCOUNTER (EncounterID),
    CONSTRAINT CK_PATIENT_STATEMENT_AmountDue CHECK (AmountDue > 0),                                                 -- BR-91
    CONSTRAINT CK_PATIENT_STATEMENT_Dates CHECK (DueDate > StatementDate),
    CONSTRAINT CK_PATIENT_STATEMENT_Status CHECK (StatementStatus IN ('Sent','Partially Paid','Paid','Overdue'))
);
