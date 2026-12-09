-- Time-based and whole-set rules that a constraint or trigger cannot check at insert time.
-- An empty result means the data satisfies these rules today.
CREATE VIEW dbo.vw_RULE_EXCEPTIONS
AS
SELECT 'BR-54' AS RuleID, ed.EncounterID AS KeyValue, 'Encounter has diagnoses but no rank-1 (primary) diagnosis' AS Issue
FROM dbo.ENCOUNTER_DIAGNOSIS AS ed
GROUP BY ed.EncounterID
HAVING SUM(CASE WHEN ed.DiagnosisRank = 1 THEN 1 ELSE 0 END) = 0
UNION ALL
SELECT 'BR-65', np.PatientID, 'Registered more than 12 months ago; remove from NEW_PATIENT and set IsNewPatient = N'
FROM dbo.NEW_PATIENT AS np JOIN dbo.PATIENT AS p ON p.PatientID = np.PatientID
WHERE p.RegistrationDate < DATEADD(MONTH, -12, CAST(GETDATE() AS DATE))
UNION ALL
SELECT 'BR-75', a.AppointmentID, 'Start time has passed but status is still Scheduled'
FROM dbo.APPOINTMENT AS a
WHERE a.AppointmentStatus = 'Scheduled' AND a.ScheduledStart < GETDATE()
UNION ALL
SELECT 'BR-91', s.StatementID, 'Past due with nothing paid; status should be Overdue'
FROM dbo.PATIENT_STATEMENT AS s
WHERE s.DueDate < CAST(GETDATE() AS DATE) AND s.StatementStatus = 'Sent'
  AND NOT EXISTS (SELECT 1 FROM dbo.PAYMENT AS py WHERE py.StatementID = s.StatementID);
