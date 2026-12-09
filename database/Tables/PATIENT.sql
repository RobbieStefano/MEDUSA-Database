-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.PATIENT
(
    PatientID         VARCHAR(10)   NOT NULL,
    FirstName         VARCHAR(50)   NOT NULL,
    LastName          VARCHAR(50)   NOT NULL,
    DateOfBirth       DATE          NOT NULL,                     -- BR-27
    Sex               CHAR(1)       NOT NULL,
    Phone             VARCHAR(20)   NULL,
    Email             VARCHAR(100)  NULL,
    Street            VARCHAR(50)   NOT NULL,
    City              VARCHAR(50)   NOT NULL,
    State             CHAR(2)       NOT NULL,
    Zip               VARCHAR(10)   NOT NULL,
    LocationID        VARCHAR(10)   NOT NULL,                     -- BR-10 preferred location
    EmployeeID        VARCHAR(10)   NOT NULL,                     -- BR-07 primary care provider
    RegistrationDate  DATE          NOT NULL,                     -- BR-28
    IsNewPatient      CHAR(1)       NOT NULL CONSTRAINT DF_PATIENT_IsNewPatient DEFAULT ('N'),
    IsChronicCare     CHAR(1)       NOT NULL CONSTRAINT DF_PATIENT_IsChronicCare DEFAULT ('N'),
    CONSTRAINT PK_PATIENT PRIMARY KEY (PatientID),
    CONSTRAINT FK_PATIENT_LOCATION FOREIGN KEY (LocationID) REFERENCES dbo.LOCATION (LocationID),
    CONSTRAINT FK_PATIENT_PROVIDER FOREIGN KEY (EmployeeID) REFERENCES dbo.PROVIDER (EmployeeID),
    CONSTRAINT CK_PATIENT_Sex CHECK (Sex IN ('F','M')),
    CONSTRAINT CK_PATIENT_Contact CHECK (Phone IS NOT NULL OR Email IS NOT NULL),                      -- BR-29
    CONSTRAINT CK_PATIENT_DateOfBirth CHECK (DateOfBirth < RegistrationDate),
    CONSTRAINT CK_PATIENT_IsNewPatient CHECK (IsNewPatient IN ('Y','N')),                               -- BR-64
    CONSTRAINT CK_PATIENT_IsChronicCare CHECK (IsChronicCare IN ('Y','N'))
);
