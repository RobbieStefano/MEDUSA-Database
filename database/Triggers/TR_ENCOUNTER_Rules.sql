-- BR-76 only completed appointments become encounters; BR-17/20 patient and provider match the appointment;
-- BR-19 check-in by administrative staff; BR-21 vitals by clinical staff
CREATE TRIGGER dbo.TR_ENCOUNTER_Rules ON dbo.ENCOUNTER AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.APPOINTMENT AS a ON a.AppointmentID = i.AppointmentID WHERE a.AppointmentStatus <> 'Completed')
        THROW 50076, 'BR-76: only a Completed appointment can result in an encounter.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.APPOINTMENT AS a ON a.AppointmentID = i.AppointmentID
               WHERE a.PatientID <> i.PatientID OR a.ProviderEmployeeID <> i.ProviderEmployeeID)
        THROW 50017, 'BR-17/20: the encounter patient and provider must match its appointment.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.EMPLOYEE AS e ON e.EmployeeID = i.CheckInEmployeeID WHERE e.EmployeeType <> 'Administrative')
        THROW 50019, 'BR-19: patients must be checked in by an administrative staff member.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.EMPLOYEE AS e ON e.EmployeeID = i.VitalsEmployeeID WHERE e.EmployeeType <> 'Clinical Staff')
        THROW 50021, 'BR-21: vitals must be taken by a clinical staff member.', 1;
END;
