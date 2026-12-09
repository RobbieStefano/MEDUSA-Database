-- BR-84 policy belongs to the encounter's patient, sequence matches coverage rank, secondary after primary;
-- BR-85 submitted by administrative staff; BR-89 a policy inactive on the visit date means Denied
CREATE TRIGGER dbo.TR_CLAIM_Rules ON dbo.CLAIM AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM inserted AS i
               JOIN dbo.ENCOUNTER AS e ON e.EncounterID = i.EncounterID
               JOIN dbo.PATIENT_INSURANCE AS pi ON pi.PolicyID = i.PolicyID
               WHERE pi.PatientID <> e.PatientID OR pi.CoverageRank <> i.ClaimSequence)
        THROW 50084, 'BR-84: the claim policy must belong to the encounter patient and ClaimSequence must match CoverageRank.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i WHERE i.ClaimSequence = 'Secondary'
               AND NOT EXISTS (SELECT 1 FROM dbo.CLAIM AS c WHERE c.EncounterID = i.EncounterID AND c.ClaimSequence = 'Primary'))
        THROW 50084, 'BR-84: a Secondary claim needs a Primary claim for the same encounter.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i JOIN dbo.EMPLOYEE AS em ON em.EmployeeID = i.EmployeeID WHERE em.EmployeeType <> 'Administrative')
        THROW 50085, 'BR-85: claims must be submitted by an administrative staff member.', 1;
    IF EXISTS (SELECT 1 FROM inserted AS i
               JOIN dbo.ENCOUNTER AS e ON e.EncounterID = i.EncounterID
               JOIN dbo.PATIENT_INSURANCE AS pi ON pi.PolicyID = i.PolicyID
               WHERE i.ClaimStatus <> 'Denied'
                 AND (CAST(e.CheckInTime AS DATE) < pi.EffectiveDate OR CAST(e.CheckInTime AS DATE) > pi.TerminationDate))
        THROW 50089, 'BR-89: a claim on a policy that was not active on the encounter date must be Denied.', 1;
END;
