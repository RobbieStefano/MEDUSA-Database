-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.APPOINTMENT
(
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
        (AppointmentStatus <> 'Cancelled' AND CancellationReason IS NULL))                                               -- BR-31
);
