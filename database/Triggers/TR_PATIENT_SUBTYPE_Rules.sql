-- BR-64: subtype rows must match the PATIENT flags; BR-69: the primary condition must be a chronic code
CREATE TRIGGER dbo.TR_NEW_PATIENT_Rules ON dbo.NEW_PATIENT AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.PATIENT AS p ON p.PatientID = i.PatientID
               WHERE p.IsNewPatient <> 'Y' OR i.FirstVisitDate < p.RegistrationDate)
        THROW 50064, 'BR-64/66: NEW_PATIENT needs PATIENT.IsNewPatient = Y and FirstVisitDate on or after RegistrationDate.', 1;
END;
GO
CREATE TRIGGER dbo.TR_CHRONIC_CARE_PATIENT_Rules ON dbo.CHRONIC_CARE_PATIENT AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.PATIENT AS p ON p.PatientID = i.PatientID
               WHERE p.IsChronicCare <> 'Y' OR i.CarePlanStartDate < p.RegistrationDate)
        THROW 50070, 'BR-64/70: CHRONIC_CARE_PATIENT needs PATIENT.IsChronicCare = Y and CarePlanStartDate on or after RegistrationDate.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.DIAGNOSIS_CODE AS d ON d.ICD10Code = i.ICD10Code WHERE d.IsChronic <> 'Y')
        THROW 50069, 'BR-69: the primary chronic condition must be a diagnosis code with IsChronic = Y.', 1;
END;
