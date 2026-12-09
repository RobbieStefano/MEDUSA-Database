-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.CLAIM
(
    ClaimID                VARCHAR(10)   NOT NULL,
    EncounterID            VARCHAR(10)   NOT NULL,                -- BR-83
    PolicyID               VARCHAR(10)   NOT NULL,
    EmployeeID             VARCHAR(10)   NULL,                    -- BR-85 submitter, blank while Ready to Submit
    ClaimSequence          VARCHAR(10)   NOT NULL,
    SubmissionDate         DATE          NULL,
    -- TotalBilled is derived (BR-87): see dbo.vw_CLAIM_TOTAL
    AllowedAmount          DECIMAL(10,2) NULL,
    InsurerPaidAmount      DECIMAL(10,2) NULL,
    PatientResponsibility  DECIMAL(10,2) NULL,
    ClaimStatus            VARCHAR(20)   NOT NULL,
    DenialReason           VARCHAR(100)  NULL,
    AdjudicationDate       DATE          NULL,
    CONSTRAINT PK_CLAIM PRIMARY KEY (ClaimID),
    CONSTRAINT FK_CLAIM_ENCOUNTER FOREIGN KEY (EncounterID) REFERENCES dbo.ENCOUNTER (EncounterID),
    CONSTRAINT FK_CLAIM_PATIENT_INSURANCE FOREIGN KEY (PolicyID) REFERENCES dbo.PATIENT_INSURANCE (PolicyID),
    CONSTRAINT FK_CLAIM_EMPLOYEE FOREIGN KEY (EmployeeID) REFERENCES dbo.EMPLOYEE (EmployeeID),
    CONSTRAINT UQ_CLAIM_EncounterSequence UNIQUE (EncounterID, ClaimSequence),
    CONSTRAINT CK_CLAIM_Sequence CHECK (ClaimSequence IN ('Primary','Secondary')),
    CONSTRAINT CK_CLAIM_Status CHECK (ClaimStatus IN ('Ready to Submit','Pending','Paid','Denied')),                  -- BR-86
    CONSTRAINT CK_CLAIM_Submission CHECK (
        (ClaimStatus = 'Ready to Submit' AND SubmissionDate IS NULL AND EmployeeID IS NULL) OR
        (ClaimStatus <> 'Ready to Submit' AND SubmissionDate IS NOT NULL AND EmployeeID IS NOT NULL)),
    CONSTRAINT CK_CLAIM_Adjudication CHECK (
        (ClaimStatus IN ('Paid','Denied') AND AdjudicationDate IS NOT NULL AND AdjudicationDate >= SubmissionDate) OR
        (ClaimStatus IN ('Ready to Submit','Pending') AND AdjudicationDate IS NULL)),
    CONSTRAINT CK_CLAIM_Amounts CHECK (
        (ClaimStatus IN ('Ready to Submit','Pending') AND AllowedAmount IS NULL AND InsurerPaidAmount IS NULL AND PatientResponsibility IS NULL) OR
        (ClaimStatus IN ('Paid','Denied') AND AllowedAmount >= 0 AND InsurerPaidAmount >= 0 AND PatientResponsibility >= 0)),  -- BR-88
    CONSTRAINT CK_CLAIM_PaidBalances CHECK (ClaimStatus <> 'Paid' OR AllowedAmount = InsurerPaidAmount + PatientResponsibility),
    CONSTRAINT CK_CLAIM_DenialReason CHECK (
        (ClaimStatus = 'Denied' AND DenialReason IS NOT NULL) OR (ClaimStatus <> 'Denied' AND DenialReason IS NULL))     -- BR-89
);
