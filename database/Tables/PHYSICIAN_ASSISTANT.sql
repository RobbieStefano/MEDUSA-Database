-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.PHYSICIAN_ASSISTANT
(
    EmployeeID            VARCHAR(10)  NOT NULL,
    PhysicianEmployeeID   VARCHAR(10)  NOT NULL,                  -- BR-48
    NCCPACertNo           VARCHAR(20)  NOT NULL,
    PALicenseNo           VARCHAR(20)  NOT NULL,
    CertExpirationDate    DATE         NOT NULL,                  -- BR-43/44
    CONSTRAINT PK_PHYSICIAN_ASSISTANT PRIMARY KEY (EmployeeID),
    CONSTRAINT FK_PHYSICIAN_ASSISTANT_PROVIDER FOREIGN KEY (EmployeeID) REFERENCES dbo.PROVIDER (EmployeeID),
    CONSTRAINT FK_PHYSICIAN_ASSISTANT_Physician FOREIGN KEY (PhysicianEmployeeID) REFERENCES dbo.PROVIDER (EmployeeID),
    CONSTRAINT CK_PHYSICIAN_ASSISTANT_NotSelf CHECK (PhysicianEmployeeID <> EmployeeID)
);
