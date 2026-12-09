-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.CHRONIC_CARE_PATIENT
(
    PatientID              VARCHAR(10)  NOT NULL,
    ICD10Code              VARCHAR(10)  NOT NULL,                 -- BR-69 primary chronic condition
    CarePlanStartDate      DATE         NOT NULL,
    FollowUpIntervalWeeks  INT          NOT NULL,
    CONSTRAINT PK_CHRONIC_CARE_PATIENT PRIMARY KEY (PatientID),
    CONSTRAINT FK_CHRONIC_CARE_PATIENT_PATIENT FOREIGN KEY (PatientID) REFERENCES dbo.PATIENT (PatientID),
    CONSTRAINT FK_CHRONIC_CARE_PATIENT_DIAGNOSIS_CODE FOREIGN KEY (ICD10Code) REFERENCES dbo.DIAGNOSIS_CODE (ICD10Code),
    CONSTRAINT CK_CHRONIC_CARE_PATIENT_Interval CHECK (FollowUpIntervalWeeks > 0)                      -- BR-70
);
