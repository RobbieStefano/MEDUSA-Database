-- BR-42, BR-46: the NP must be a Nurse Practitioner provider; the collaborating provider must be a Physician
CREATE TRIGGER dbo.TR_NURSE_PRACTITIONER_Rules ON dbo.NURSE_PRACTITIONER AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.PROVIDER AS p ON p.EmployeeID = i.EmployeeID WHERE p.ProviderType <> 'Nurse Practitioner')
        THROW 50042, 'BR-42: NURSE_PRACTITIONER rows must have ProviderType = Nurse Practitioner.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.PROVIDER AS p ON p.EmployeeID = i.PhysicianEmployeeID WHERE p.ProviderType <> 'Physician')
        THROW 50046, 'BR-46: a nurse practitioner must collaborate with a Physician.', 1;
END;
