-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.NEW_PATIENT
(
    PatientID       VARCHAR(10)  NOT NULL,
    FirstVisitDate  DATE         NULL,                            -- BR-66 blank until first completed encounter
    ReferralSource  VARCHAR(30)  NOT NULL,
    CONSTRAINT PK_NEW_PATIENT PRIMARY KEY (PatientID),
    CONSTRAINT FK_NEW_PATIENT_PATIENT FOREIGN KEY (PatientID) REFERENCES dbo.PATIENT (PatientID)
);
