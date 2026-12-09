-- BR-12 scheduler is administrative; BR-15 no provider double-booking; BR-74 no patient double-booking;
-- BR-67 / BR-71 visit types limited to the matching patient subtype
CREATE TRIGGER dbo.TR_APPOINTMENT_Rules ON dbo.APPOINTMENT AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.EMPLOYEE AS e ON e.EmployeeID = i.SchedulerEmployeeID WHERE e.EmployeeType <> 'Administrative')
        THROW 50012, 'BR-12: appointments must be scheduled by an administrative staff member.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.APPOINTMENT AS a
                 ON a.ProviderEmployeeID = i.ProviderEmployeeID AND a.AppointmentID <> i.AppointmentID
               WHERE i.AppointmentStatus <> 'Cancelled' AND a.AppointmentStatus <> 'Cancelled'
                 AND a.ScheduledStart < DATEADD(MINUTE, i.DurationMin, i.ScheduledStart)
                 AND i.ScheduledStart < DATEADD(MINUTE, a.DurationMin, a.ScheduledStart))
        THROW 50015, 'BR-15: the provider already has an overlapping appointment.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.APPOINTMENT AS a
                 ON a.PatientID = i.PatientID AND a.AppointmentID <> i.AppointmentID
               WHERE i.AppointmentStatus <> 'Cancelled' AND a.AppointmentStatus <> 'Cancelled'
                 AND a.ScheduledStart < DATEADD(MINUTE, i.DurationMin, i.ScheduledStart)
                 AND i.ScheduledStart < DATEADD(MINUTE, a.DurationMin, a.ScheduledStart))
        THROW 50074, 'BR-74: the patient already has an overlapping appointment.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i WHERE i.VisitType = 'New Patient'
               AND NOT EXISTS (SELECT 1 FROM dbo.NEW_PATIENT AS n WHERE n.PatientID = i.PatientID))
        THROW 50067, 'BR-67: a New Patient appointment can only be booked for a NEW_PATIENT.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i WHERE i.VisitType = 'Chronic Care'
               AND NOT EXISTS (SELECT 1 FROM dbo.CHRONIC_CARE_PATIENT AS c WHERE c.PatientID = i.PatientID))
        THROW 50071, 'BR-71: a Chronic Care appointment can only be booked for a CHRONIC_CARE_PATIENT.', 1;
END;
