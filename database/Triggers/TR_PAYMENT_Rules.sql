-- BR-23 received by administrative staff; BR-92 insurance payments match a Paid claim on the same encounter;
-- BR-93 statement payments are for the same encounter and never exceed AmountDue
CREATE TRIGGER dbo.TR_PAYMENT_Rules ON dbo.PAYMENT AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.EMPLOYEE AS e ON e.EmployeeID = i.EmployeeID WHERE e.EmployeeType <> 'Administrative')
        THROW 50023, 'BR-23: payments must be received by an administrative staff member.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.CLAIM AS c ON c.ClaimID = i.ClaimID
               WHERE c.ClaimStatus <> 'Paid' OR c.EncounterID <> i.EncounterID OR c.InsurerPaidAmount <> i.Amount
                  OR i.PaymentDate < c.AdjudicationDate)
        THROW 50092, 'BR-92: an insurance payment must match a Paid claim on the same encounter (amount = InsurerPaidAmount).', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.PATIENT_STATEMENT AS s ON s.StatementID = i.StatementID
               WHERE s.EncounterID <> i.EncounterID OR i.PaymentDate < s.StatementDate)
        THROW 50093, 'BR-93: a statement payment must be for the same encounter and on or after the statement date.', 1;
    IF EXISTS (SELECT 1 FROM dbo.PATIENT_STATEMENT AS s
               WHERE s.StatementID IN (SELECT StatementID FROM inserted)
                 AND s.AmountDue < (SELECT SUM(p.Amount) FROM dbo.PAYMENT AS p WHERE p.StatementID = s.StatementID))
        THROW 50093, 'BR-93: payments on a statement cannot add up to more than its AmountDue.', 1;
END;
