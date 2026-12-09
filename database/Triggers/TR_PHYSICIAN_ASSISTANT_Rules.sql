-- BR-43, BR-48: the PA must be a Physician Assistant provider; the collaborating provider must be a Physician
CREATE TRIGGER dbo.TR_PHYSICIAN_ASSISTANT_Rules ON dbo.PHYSICIAN_ASSISTANT AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.PROVIDER AS p ON p.EmployeeID = i.EmployeeID WHERE p.ProviderType <> 'Physician Assistant')
        THROW 50043, 'BR-43: PHYSICIAN_ASSISTANT rows must have ProviderType = Physician Assistant.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.PROVIDER AS p ON p.EmployeeID = i.PhysicianEmployeeID WHERE p.ProviderType <> 'Physician')
        THROW 50048, 'BR-48: a physician assistant must collaborate with a Physician.', 1;
END;
