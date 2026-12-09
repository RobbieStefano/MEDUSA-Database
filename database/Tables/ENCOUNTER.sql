-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.ENCOUNTER
(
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
    CONSTRAINT CK_ENCOUNTER_FollowUpWeeks CHECK (FollowUpWeeks IS NULL OR FollowUpWeeks > 0)                                 -- BR-37
);
