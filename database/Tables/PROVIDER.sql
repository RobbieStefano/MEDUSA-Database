-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.PROVIDER
(
    EmployeeID            VARCHAR(10)  NOT NULL,
    ProviderType          VARCHAR(20)  NOT NULL,
    Specialty             VARCHAR(30)  NOT NULL,
    NPI                   CHAR(10)     NOT NULL,                  -- BR-26
    AcceptingNewPatients  CHAR(1)      NOT NULL,
    CONSTRAINT PK_PROVIDER PRIMARY KEY (EmployeeID),
    CONSTRAINT FK_PROVIDER_EMPLOYEE FOREIGN KEY (EmployeeID) REFERENCES dbo.EMPLOYEE (EmployeeID),
    CONSTRAINT UQ_PROVIDER_NPI UNIQUE (NPI),
    CONSTRAINT CK_PROVIDER_ProviderType CHECK (ProviderType IN ('Physician','Nurse Practitioner','Physician Assistant')),  -- BR-40
    CONSTRAINT CK_PROVIDER_AcceptingNewPatients CHECK (AcceptingNewPatients IN ('Y','N'))
);
