-- BR-61: ChargeAmount is derived = Units x StandardFee (never stored)
CREATE VIEW dbo.vw_ENCOUNTER_SERVICE_CHARGE
AS
SELECT es.EncounterID, es.LineNumber, es.CPTCode, pc.Description, es.Units, pc.StandardFee,
       CAST(es.Units * pc.StandardFee AS DECIMAL(10,2)) AS ChargeAmount
FROM dbo.ENCOUNTER_SERVICE AS es
JOIN dbo.PROCEDURE_CODE AS pc ON pc.CPTCode = es.CPTCode;
