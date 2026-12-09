-- BR-03, BR-40: a PROVIDER row must belong to an employee whose EmployeeType is Provider
CREATE TRIGGER dbo.TR_PROVIDER_Rules ON dbo.PROVIDER AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.EMPLOYEE AS e ON e.EmployeeID = i.EmployeeID WHERE e.EmployeeType <> 'Provider')
        THROW 50003, 'BR-03: only employees with EmployeeType = Provider can be in PROVIDER.', 1;
END;
