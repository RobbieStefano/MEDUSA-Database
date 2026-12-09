-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.PATIENT_INSURANCE
(
    PolicyID                VARCHAR(10)  NOT NULL,
    PatientID               VARCHAR(10)  NOT NULL,                -- BR-79
    PlanID                  VARCHAR(10)  NOT NULL,
    MemberID                VARCHAR(20)  NOT NULL,                -- BR-80
    GroupNumber             VARCHAR(20)  NULL,
    CoverageRank            VARCHAR(10)  NOT NULL,
    SubscriberRelationship  VARCHAR(25)  NOT NULL,
    EffectiveDate           DATE         NOT NULL,
    TerminationDate         DATE         NULL,
    CONSTRAINT PK_PATIENT_INSURANCE PRIMARY KEY (PolicyID),
    CONSTRAINT FK_PATIENT_INSURANCE_PATIENT FOREIGN KEY (PatientID) REFERENCES dbo.PATIENT (PatientID),
    CONSTRAINT FK_PATIENT_INSURANCE_INSURANCE_PLAN FOREIGN KEY (PlanID) REFERENCES dbo.INSURANCE_PLAN (PlanID),
    CONSTRAINT CK_PATIENT_INSURANCE_CoverageRank CHECK (CoverageRank IN ('Primary','Secondary')),
    CONSTRAINT CK_PATIENT_INSURANCE_Relationship CHECK (SubscriberRelationship IN ('Self','Spouse','Child of Subscriber')),
    CONSTRAINT CK_PATIENT_INSURANCE_Dates CHECK (TerminationDate IS NULL OR TerminationDate > EffectiveDate)
);
