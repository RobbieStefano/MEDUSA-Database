-- BR-87: TotalBilled is derived = sum of the encounter's ChargeAmount
CREATE VIEW dbo.vw_CLAIM_TOTAL
AS
SELECT c.ClaimID, c.EncounterID, c.PolicyID, c.ClaimSequence, c.ClaimStatus, c.SubmissionDate,
       COALESCE(t.TotalBilled, 0) AS TotalBilled,
       c.AllowedAmount, c.InsurerPaidAmount, c.PatientResponsibility, c.DenialReason, c.AdjudicationDate
FROM dbo.CLAIM AS c
LEFT JOIN (SELECT EncounterID, CAST(SUM(ChargeAmount) AS DECIMAL(10,2)) AS TotalBilled
           FROM dbo.vw_ENCOUNTER_SERVICE_CHARGE GROUP BY EncounterID) AS t ON t.EncounterID = c.EncounterID;
