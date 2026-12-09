"""Source of truth for the MEDUSA table DDL. Run gen_ddl.py to write database/Tables/*.sql."""
V10 = "VARCHAR(10)"
MONEY = "DECIMAL(10,2)"
YN = lambda t, c: f"CONSTRAINT CK_{t}_{c} CHECK ({c} IN ('Y','N'))"

TABLES = [
# ------------------------------------------------------------------ reference / practice
("LOCATION", """
    LocationID      VARCHAR(10)   NOT NULL,
    LocationName    VARCHAR(50)   NOT NULL,
    Street          VARCHAR(50)   NOT NULL,
    City            VARCHAR(50)   NOT NULL,
    State           CHAR(2)       NOT NULL,
    Zip             VARCHAR(10)   NOT NULL,
    Phone           VARCHAR(20)   NOT NULL,
    WeekdayHours    VARCHAR(30)   NOT NULL,   -- BR-39 required
    SaturdayHours   VARCHAR(30)   NULL,       -- BR-39 blank = closed Saturdays
    CONSTRAINT PK_LOCATION PRIMARY KEY (LocationID)"""),
("PAYER", """
    PayerID         VARCHAR(10)   NOT NULL,
    PayerName       VARCHAR(50)   NOT NULL,
    PayerType       VARCHAR(40)   NOT NULL,
    ClaimsPhone     VARCHAR(20)   NULL,
    CONSTRAINT PK_PAYER PRIMARY KEY (PayerID)"""),
("DIAGNOSIS_CODE", """
    ICD10Code       VARCHAR(10)   NOT NULL,
    Description     VARCHAR(100)  NOT NULL,
    Category        VARCHAR(20)   NOT NULL,
    IsChronic       CHAR(1)       NOT NULL,
    CONSTRAINT PK_DIAGNOSIS_CODE PRIMARY KEY (ICD10Code),
    CONSTRAINT CK_DIAGNOSIS_CODE_Category CHECK (Category IN ('Preventive','Chronic','Acute','Procedural')),
    CONSTRAINT CK_DIAGNOSIS_CODE_IsChronic CHECK (IsChronic IN ('Y','N'))      -- BR-50"""),
("PROCEDURE_CODE", """
    CPTCode         VARCHAR(10)   NOT NULL,
    Description     VARCHAR(100)  NOT NULL,
    Category        VARCHAR(30)   NOT NULL,
    StandardFee     DECIMAL(10,2) NOT NULL,
    CONSTRAINT PK_PROCEDURE_CODE PRIMARY KEY (CPTCode),
    CONSTRAINT CK_PROCEDURE_CODE_StandardFee CHECK (StandardFee >= 0)          -- BR-56"""),
("EMPLOYEE", """
    EmployeeID            VARCHAR(10)  NOT NULL,
    FirstName             VARCHAR(50)  NOT NULL,
    LastName              VARCHAR(50)  NOT NULL,
    JobTitle              VARCHAR(50)  NOT NULL,
    EmployeeType          VARCHAR(20)  NOT NULL,
    HireDate              DATE         NOT NULL,                  -- BR-25
    LocationID            VARCHAR(10)  NOT NULL,                  -- BR-01/02
    SupervisorEmployeeID  VARCHAR(10)  NULL,                      -- BR-04/05
    CONSTRAINT PK_EMPLOYEE PRIMARY KEY (EmployeeID),
    CONSTRAINT FK_EMPLOYEE_LOCATION FOREIGN KEY (LocationID) REFERENCES dbo.LOCATION (LocationID),
    CONSTRAINT FK_EMPLOYEE_Supervisor FOREIGN KEY (SupervisorEmployeeID) REFERENCES dbo.EMPLOYEE (EmployeeID),
    CONSTRAINT CK_EMPLOYEE_EmployeeType CHECK (EmployeeType IN ('Provider','Clinical Staff','Administrative')),   -- BR-03
    CONSTRAINT CK_EMPLOYEE_NotOwnSupervisor CHECK (SupervisorEmployeeID IS NULL OR SupervisorEmployeeID <> EmployeeID)  -- BR-06"""),
("PROVIDER", """
    EmployeeID            VARCHAR(10)  NOT NULL,
    ProviderType          VARCHAR(20)  NOT NULL,
    Specialty             VARCHAR(30)  NOT NULL,
    NPI                   CHAR(10)     NOT NULL,                  -- BR-26
    AcceptingNewPatients  CHAR(1)      NOT NULL,
    CONSTRAINT PK_PROVIDER PRIMARY KEY (EmployeeID),
    CONSTRAINT FK_PROVIDER_EMPLOYEE FOREIGN KEY (EmployeeID) REFERENCES dbo.EMPLOYEE (EmployeeID),
    CONSTRAINT UQ_PROVIDER_NPI UNIQUE (NPI),
    CONSTRAINT CK_PROVIDER_ProviderType CHECK (ProviderType IN ('Physician','Nurse Practitioner','Physician Assistant')),  -- BR-40
    CONSTRAINT CK_PROVIDER_AcceptingNewPatients CHECK (AcceptingNewPatients IN ('Y','N'))"""),
("NURSE_PRACTITIONER", """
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
    CONSTRAINT CK_NURSE_PRACTITIONER_NotSelf CHECK (PhysicianEmployeeID <> EmployeeID)"""),
("PHYSICIAN_ASSISTANT", """
    EmployeeID            VARCHAR(10)  NOT NULL,
    PhysicianEmployeeID   VARCHAR(10)  NOT NULL,                  -- BR-48
    NCCPACertNo           VARCHAR(20)  NOT NULL,
    PALicenseNo           VARCHAR(20)  NOT NULL,
    CertExpirationDate    DATE         NOT NULL,                  -- BR-43/44
    CONSTRAINT PK_PHYSICIAN_ASSISTANT PRIMARY KEY (EmployeeID),
    CONSTRAINT FK_PHYSICIAN_ASSISTANT_PROVIDER FOREIGN KEY (EmployeeID) REFERENCES dbo.PROVIDER (EmployeeID),
    CONSTRAINT FK_PHYSICIAN_ASSISTANT_Physician FOREIGN KEY (PhysicianEmployeeID) REFERENCES dbo.PROVIDER (EmployeeID),
    CONSTRAINT CK_PHYSICIAN_ASSISTANT_NotSelf CHECK (PhysicianEmployeeID <> EmployeeID)"""),
("INSURANCE_PLAN", """
    PlanID            VARCHAR(10)   NOT NULL,
    PayerID           VARCHAR(10)   NOT NULL,                     -- BR-77
    PlanName          VARCHAR(60)   NOT NULL,
    PlanType          VARCHAR(30)   NOT NULL,
    PrimaryCareCopay  DECIMAL(10,2) NOT NULL,
    AnnualDeductible  DECIMAL(10,2) NOT NULL,
    CoinsuranceRate   DECIMAL(4,3)  NOT NULL,
    CONSTRAINT PK_INSURANCE_PLAN PRIMARY KEY (PlanID),
    CONSTRAINT FK_INSURANCE_PLAN_PAYER FOREIGN KEY (PayerID) REFERENCES dbo.PAYER (PayerID),
    CONSTRAINT CK_INSURANCE_PLAN_Amounts CHECK (PrimaryCareCopay >= 0 AND AnnualDeductible >= 0),      -- BR-78
    CONSTRAINT CK_INSURANCE_PLAN_Coinsurance CHECK (CoinsuranceRate BETWEEN 0 AND 1)"""),
# ------------------------------------------------------------------ patients
("PATIENT", """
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
    CONSTRAINT CK_PATIENT_IsChronicCare CHECK (IsChronicCare IN ('Y','N'))"""),
("NEW_PATIENT", """
    PatientID       VARCHAR(10)  NOT NULL,
    FirstVisitDate  DATE         NULL,                            -- BR-66 blank until first completed encounter
    ReferralSource  VARCHAR(30)  NOT NULL,
    CONSTRAINT PK_NEW_PATIENT PRIMARY KEY (PatientID),
    CONSTRAINT FK_NEW_PATIENT_PATIENT FOREIGN KEY (PatientID) REFERENCES dbo.PATIENT (PatientID)"""),
("CHRONIC_CARE_PATIENT", """
    PatientID              VARCHAR(10)  NOT NULL,
    ICD10Code              VARCHAR(10)  NOT NULL,                 -- BR-69 primary chronic condition
    CarePlanStartDate      DATE         NOT NULL,
    FollowUpIntervalWeeks  INT          NOT NULL,
    CONSTRAINT PK_CHRONIC_CARE_PATIENT PRIMARY KEY (PatientID),
    CONSTRAINT FK_CHRONIC_CARE_PATIENT_PATIENT FOREIGN KEY (PatientID) REFERENCES dbo.PATIENT (PatientID),
    CONSTRAINT FK_CHRONIC_CARE_PATIENT_DIAGNOSIS_CODE FOREIGN KEY (ICD10Code) REFERENCES dbo.DIAGNOSIS_CODE (ICD10Code),
    CONSTRAINT CK_CHRONIC_CARE_PATIENT_Interval CHECK (FollowUpIntervalWeeks > 0)                      -- BR-70"""),
("PATIENT_INSURANCE", """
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
    CONSTRAINT CK_PATIENT_INSURANCE_Dates CHECK (TerminationDate IS NULL OR TerminationDate > EffectiveDate)"""),
# ------------------------------------------------------------------ scheduling and visits
("APPOINTMENT", """
    AppointmentID        VARCHAR(10)   NOT NULL,
    PatientID            VARCHAR(10)   NOT NULL,                  -- BR-14
    ProviderEmployeeID   VARCHAR(10)   NOT NULL,                  -- BR-13
    LocationID           VARCHAR(10)   NOT NULL,                  -- BR-11
    SchedulerEmployeeID  VARCHAR(10)   NOT NULL,                  -- BR-12
    BookedDate           DATE          NOT NULL,
    BookingChannel       VARCHAR(20)   NOT NULL,
    ScheduledStart       DATETIME2(0)  NOT NULL,
    DurationMin          INT           NOT NULL,
    VisitType            VARCHAR(20)   NOT NULL,
    ReasonForVisit       VARCHAR(100)  NOT NULL,
    AppointmentStatus    VARCHAR(15)   NOT NULL,
    CancellationReason   VARCHAR(50)   NULL,
    CONSTRAINT PK_APPOINTMENT PRIMARY KEY (AppointmentID),
    CONSTRAINT FK_APPOINTMENT_PATIENT FOREIGN KEY (PatientID) REFERENCES dbo.PATIENT (PatientID),
    CONSTRAINT FK_APPOINTMENT_PROVIDER FOREIGN KEY (ProviderEmployeeID) REFERENCES dbo.PROVIDER (EmployeeID),
    CONSTRAINT FK_APPOINTMENT_LOCATION FOREIGN KEY (LocationID) REFERENCES dbo.LOCATION (LocationID),
    CONSTRAINT FK_APPOINTMENT_Scheduler FOREIGN KEY (SchedulerEmployeeID) REFERENCES dbo.EMPLOYEE (EmployeeID),
    CONSTRAINT CK_APPOINTMENT_BookingChannel CHECK (BookingChannel IN ('Phone','Patient Portal','Front Desk')),          -- BR-73
    CONSTRAINT CK_APPOINTMENT_DurationMin CHECK (DurationMin > 0),                                                       -- BR-32
    CONSTRAINT CK_APPOINTMENT_BookedDate CHECK (BookedDate <= CAST(ScheduledStart AS DATE)),                             -- BR-33
    CONSTRAINT CK_APPOINTMENT_VisitType CHECK (VisitType IN ('Wellness','Chronic Care','Acute','New Patient','Procedure')),
    CONSTRAINT CK_APPOINTMENT_Status CHECK (AppointmentStatus IN ('Scheduled','Completed','No-Show','Cancelled')),       -- BR-30/76
    CONSTRAINT CK_APPOINTMENT_CancellationReason CHECK (
        (AppointmentStatus = 'Cancelled' AND CancellationReason IS NOT NULL) OR
        (AppointmentStatus <> 'Cancelled' AND CancellationReason IS NULL))                                               -- BR-31"""),
("ENCOUNTER", """
    EncounterID         VARCHAR(10)   NOT NULL,
    AppointmentID       VARCHAR(10)   NOT NULL,                   -- BR-18
    PatientID           VARCHAR(10)   NOT NULL,                   -- BR-17
    ProviderEmployeeID  VARCHAR(10)   NOT NULL,                   -- BR-20
    CheckInEmployeeID   VARCHAR(10)   NOT NULL,                   -- BR-19
    VitalsEmployeeID    VARCHAR(10)   NULL,                       -- BR-21
    InsuranceVerified   CHAR(1)       NOT NULL,                   -- BR-82
    CheckInTime         DATETIME2(0)  NOT NULL,
    RoomedTime          DATETIME2(0)  NULL,
    CheckOutTime        DATETIME2(0)  NULL,
    HeightIn            DECIMAL(4,1)  NULL,
    WeightLb            DECIMAL(5,1)  NULL,
    BPSystolic          INT           NULL,
    BPDiastolic         INT           NULL,
    HeartRate           INT           NULL,
    TempF               DECIMAL(4,1)  NULL,
    ChiefComplaint      VARCHAR(100)  NOT NULL,
    EncounterStatus     VARCHAR(15)   NOT NULL,
    FollowUpWeeks       INT           NULL,
    CONSTRAINT PK_ENCOUNTER PRIMARY KEY (EncounterID),
    CONSTRAINT FK_ENCOUNTER_APPOINTMENT FOREIGN KEY (AppointmentID) REFERENCES dbo.APPOINTMENT (AppointmentID),
    CONSTRAINT FK_ENCOUNTER_PATIENT FOREIGN KEY (PatientID) REFERENCES dbo.PATIENT (PatientID),
    CONSTRAINT FK_ENCOUNTER_PROVIDER FOREIGN KEY (ProviderEmployeeID) REFERENCES dbo.PROVIDER (EmployeeID),
    CONSTRAINT FK_ENCOUNTER_CheckIn FOREIGN KEY (CheckInEmployeeID) REFERENCES dbo.EMPLOYEE (EmployeeID),
    CONSTRAINT FK_ENCOUNTER_Vitals FOREIGN KEY (VitalsEmployeeID) REFERENCES dbo.EMPLOYEE (EmployeeID),
    CONSTRAINT CK_ENCOUNTER_InsuranceVerified CHECK (InsuranceVerified IN ('Y','N')),
    CONSTRAINT CK_ENCOUNTER_Status CHECK (EncounterStatus IN ('In Progress','Complete')),
    CONSTRAINT CK_ENCOUNTER_TimeOrder CHECK ((RoomedTime IS NULL OR RoomedTime > CheckInTime) AND
                                             (CheckOutTime IS NULL OR CheckOutTime > COALESCE(RoomedTime, CheckInTime))),   -- BR-34
    CONSTRAINT CK_ENCOUNTER_CheckOut CHECK ((EncounterStatus = 'Complete' AND CheckOutTime IS NOT NULL) OR
                                            (EncounterStatus <> 'Complete' AND CheckOutTime IS NULL)),                       -- BR-35
    CONSTRAINT CK_ENCOUNTER_Vitals CHECK ((HeightIn IS NULL OR HeightIn BETWEEN 10 AND 96) AND
                                          (WeightLb IS NULL OR WeightLb BETWEEN 1 AND 1000) AND
                                          (BPSystolic IS NULL OR BPSystolic BETWEEN 50 AND 260) AND
                                          (BPDiastolic IS NULL OR BPDiastolic BETWEEN 30 AND 160) AND
                                          (HeartRate IS NULL OR HeartRate BETWEEN 20 AND 250) AND
                                          (TempF IS NULL OR TempF BETWEEN 90 AND 110)),                                       -- BR-36
    CONSTRAINT CK_ENCOUNTER_FollowUpWeeks CHECK (FollowUpWeeks IS NULL OR FollowUpWeeks > 0)                                 -- BR-37"""),
("ENCOUNTER_DIAGNOSIS", """
    EncounterID    VARCHAR(10)  NOT NULL,
    ICD10Code      VARCHAR(10)  NOT NULL,
    DiagnosisRank  INT          NOT NULL,
    CONSTRAINT PK_ENCOUNTER_DIAGNOSIS PRIMARY KEY (EncounterID, ICD10Code),                     -- BR-55 no repeated code
    CONSTRAINT FK_ENCOUNTER_DIAGNOSIS_ENCOUNTER FOREIGN KEY (EncounterID) REFERENCES dbo.ENCOUNTER (EncounterID),
    CONSTRAINT FK_ENCOUNTER_DIAGNOSIS_DIAGNOSIS_CODE FOREIGN KEY (ICD10Code) REFERENCES dbo.DIAGNOSIS_CODE (ICD10Code),
    CONSTRAINT UQ_ENCOUNTER_DIAGNOSIS_Rank UNIQUE (EncounterID, DiagnosisRank),                 -- BR-53
    CONSTRAINT CK_ENCOUNTER_DIAGNOSIS_Rank CHECK (DiagnosisRank > 0)"""),
("ENCOUNTER_SERVICE", """
    EncounterID  VARCHAR(10)  NOT NULL,
    LineNumber   INT          NOT NULL,
    CPTCode      VARCHAR(10)  NOT NULL,                           -- BR-57
    Units        INT          NOT NULL,
    -- ChargeAmount is derived (BR-61): see dbo.vw_ENCOUNTER_SERVICE_CHARGE
    CONSTRAINT PK_ENCOUNTER_SERVICE PRIMARY KEY (EncounterID, LineNumber),
    CONSTRAINT FK_ENCOUNTER_SERVICE_ENCOUNTER FOREIGN KEY (EncounterID) REFERENCES dbo.ENCOUNTER (EncounterID),
    CONSTRAINT FK_ENCOUNTER_SERVICE_PROCEDURE_CODE FOREIGN KEY (CPTCode) REFERENCES dbo.PROCEDURE_CODE (CPTCode),
    CONSTRAINT CK_ENCOUNTER_SERVICE_LineNumber CHECK (LineNumber > 0),                         -- BR-59
    CONSTRAINT CK_ENCOUNTER_SERVICE_Units CHECK (Units > 0)                                    -- BR-60"""),
("SERVICE_JUSTIFICATION", """
    EncounterID  VARCHAR(10)  NOT NULL,
    LineNumber   INT          NOT NULL,
    ICD10Code    VARCHAR(10)  NOT NULL,
    CONSTRAINT PK_SERVICE_JUSTIFICATION PRIMARY KEY (EncounterID, LineNumber, ICD10Code),
    CONSTRAINT FK_SERVICE_JUSTIFICATION_ENCOUNTER_SERVICE FOREIGN KEY (EncounterID, LineNumber)
        REFERENCES dbo.ENCOUNTER_SERVICE (EncounterID, LineNumber),                             -- BR-62
    CONSTRAINT FK_SERVICE_JUSTIFICATION_ENCOUNTER_DIAGNOSIS FOREIGN KEY (EncounterID, ICD10Code)
        REFERENCES dbo.ENCOUNTER_DIAGNOSIS (EncounterID, ICD10Code)                             -- BR-63 code must be on the same encounter"""),
# ------------------------------------------------------------------ claims and billing
("CLAIM", """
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
        (ClaimStatus = 'Denied' AND DenialReason IS NOT NULL) OR (ClaimStatus <> 'Denied' AND DenialReason IS NULL))     -- BR-89"""),
("PATIENT_STATEMENT", """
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
    CONSTRAINT CK_PATIENT_STATEMENT_Status CHECK (StatementStatus IN ('Sent','Partially Paid','Paid','Overdue'))"""),
("PAYMENT", """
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
    CONSTRAINT CK_PAYMENT_Method CHECK (PaymentMethod IN ('Card','HSA/FSA Card','Cash','Check','Online','EFT'))       -- BR-94"""),
]
LOAD_ORDER = [t for t, _ in TABLES]
