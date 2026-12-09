-- BR-09: a provider can be assigned as PCP only while AcceptingNewPatients = Y
CREATE TRIGGER dbo.TR_PATIENT_Rules ON dbo.PATIENT AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF UPDATE(EmployeeID) AND EXISTS (
        SELECT 1 FROM inserted AS i
        LEFT JOIN deleted AS d ON d.PatientID = i.PatientID
        JOIN dbo.PROVIDER AS p ON p.EmployeeID = i.EmployeeID
        WHERE p.AcceptingNewPatients = 'N' AND (d.PatientID IS NULL OR d.EmployeeID <> i.EmployeeID))
        THROW 50009, 'BR-09: the chosen PCP is not accepting new patients.', 1;
END;
