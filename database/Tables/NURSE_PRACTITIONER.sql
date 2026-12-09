-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.NURSE_PRACTITIONER
(
    EmployeeID            VARCHAR(10)  NOT NULL,
    PhysicianEmployeeID   VARCHAR(10)  NOT NULL,                  -- BR-46
    NPCertification       VARCHAR(20)  NOT NULL,
    CertifyingBody        VARCHAR(10)  NOT NULL,
    RNLicenseNo           VARCHAR(20)  NOT NULL,
    CertExpirationDate    DATE         NOT NULL,                  -- BR-42/44
    CONSTRAINT PK_NURSE_PRACTITIONER PRIMARY KEY (EmployeeID),
    CONSTRAINT FK_NURSE_PRACTITIONER_PROVIDER FOREIGN KEY (EmployeeID) REFERENCES dbo.PROVIDER (EmployeeID),
    CONSTRAINT FK_NURSE_PRACTITIONER_Physician FOREIGN KEY (PhysicianEmployeeID) REFERENCES dbo.PROVIDER (EmployeeID),
    CONSTRAINT CK_NURSE_PRACTITIONER_CertifyingBody CHECK (CertifyingBody IN ('AANPCB','ANCC','PNCB')),
    CONSTRAINT CK_NURSE_PRACTITIONER_NotSelf CHECK (PhysicianEmployeeID <> EmployeeID)
);
