/* MEDUSA integrity tests. Every test tries something the design must REJECT, inside a transaction that is
   always rolled back, so the data is never changed. PASS = the database refused it. Run after Deploy.ps1. */
SET NOCOUNT ON; SET XACT_ABORT OFF;
DECLARE @r TABLE (Test VARCHAR(80), Result VARCHAR(4), Message NVARCHAR(400));
DECLARE @p VARCHAR(10), @a VARCHAR(10), @e VARCHAR(10), @x VARCHAR(10);

-- 1. Foreign key: appointment for a patient that does not exist
BEGIN TRY BEGIN TRAN;
  INSERT dbo.APPOINTMENT VALUES ('TEST1','NOPE','E1002','L01','E1040','2026-12-01','Phone','2026-12-20 09:00',30,'Acute','Test','Scheduled',NULL);
  ROLLBACK; INSERT @r VALUES ('FK: APPOINTMENT.PatientID must exist','FAIL',NULL);
END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; INSERT @r VALUES ('FK: APPOINTMENT.PatientID must exist','PASS',ERROR_MESSAGE()); END CATCH;

-- 2. Referential integrity on delete: a location that patients and employees reference
BEGIN TRY BEGIN TRAN; DELETE dbo.LOCATION WHERE LocationID = 'L01';
  ROLLBACK; INSERT @r VALUES ('FK: cannot delete a referenced LOCATION','FAIL',NULL);
END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; INSERT @r VALUES ('FK: cannot delete a referenced LOCATION','PASS',ERROR_MESSAGE()); END CATCH;

-- 3. Primary key: duplicate PatientID
SELECT TOP 1 @p = PatientID FROM dbo.PATIENT;
BEGIN TRY BEGIN TRAN;
  INSERT dbo.PATIENT (PatientID,FirstName,LastName,DateOfBirth,Sex,Phone,Street,City,State,Zip,LocationID,EmployeeID,RegistrationDate)
  SELECT PatientID,'Dup','Dup',DateOfBirth,Sex,Phone,Street,City,State,Zip,LocationID,EmployeeID,RegistrationDate FROM dbo.PATIENT WHERE PatientID=@p;
  ROLLBACK; INSERT @r VALUES ('PK: duplicate PatientID','FAIL',NULL);
END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; INSERT @r VALUES ('PK: duplicate PatientID','PASS',ERROR_MESSAGE()); END CATCH;

-- 4. BR-29 CHECK: patient with neither phone nor email
BEGIN TRY BEGIN TRAN; UPDATE dbo.PATIENT SET Phone = NULL, Email = NULL WHERE PatientID = @p;
  ROLLBACK; INSERT @r VALUES ('BR-29: phone or email required','FAIL',NULL);
END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; INSERT @r VALUES ('BR-29: phone or email required','PASS',ERROR_MESSAGE()); END CATCH;

-- 5. BR-31 CHECK: cancelled appointment without a reason
SELECT TOP 1 @a = AppointmentID FROM dbo.APPOINTMENT WHERE AppointmentStatus = 'Scheduled';
BEGIN TRY BEGIN TRAN; UPDATE dbo.APPOINTMENT SET AppointmentStatus = 'Cancelled', CancellationReason = NULL WHERE AppointmentID = @a;
  ROLLBACK; INSERT @r VALUES ('BR-31: cancellation reason required','FAIL',NULL);
END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; INSERT @r VALUES ('BR-31: cancellation reason required','PASS',ERROR_MESSAGE()); END CATCH;

-- 6. BR-12 trigger: appointment scheduled by a provider instead of administrative staff
BEGIN TRY BEGIN TRAN; UPDATE dbo.APPOINTMENT SET SchedulerEmployeeID = ProviderEmployeeID WHERE AppointmentID = @a;
  ROLLBACK; INSERT @r VALUES ('BR-12: scheduler must be administrative','FAIL',NULL);
END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; INSERT @r VALUES ('BR-12: scheduler must be administrative','PASS',ERROR_MESSAGE()); END CATCH;

-- 7. BR-15 trigger: double-book a provider at the same time with another patient
BEGIN TRY BEGIN TRAN;
  INSERT dbo.APPOINTMENT (AppointmentID,PatientID,ProviderEmployeeID,LocationID,SchedulerEmployeeID,BookedDate,BookingChannel,ScheduledStart,DurationMin,VisitType,ReasonForVisit,AppointmentStatus)
  SELECT TOP 1 'TEST7', p.PatientID, a.ProviderEmployeeID, a.LocationID, a.SchedulerEmployeeID, a.BookedDate, 'Phone', a.ScheduledStart, a.DurationMin, 'Acute', 'Test', 'Scheduled'
  FROM dbo.APPOINTMENT a JOIN dbo.PATIENT p ON p.PatientID <> a.PatientID
  WHERE a.AppointmentStatus = 'Completed'
    AND NOT EXISTS (SELECT 1 FROM dbo.APPOINTMENT b WHERE b.PatientID = p.PatientID AND b.AppointmentStatus <> 'Cancelled'
                    AND b.ScheduledStart < DATEADD(MINUTE, a.DurationMin, a.ScheduledStart) AND a.ScheduledStart < DATEADD(MINUTE, b.DurationMin, b.ScheduledStart));
  ROLLBACK; INSERT @r VALUES ('BR-15: no provider double-booking','FAIL',NULL);
END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; INSERT @r VALUES ('BR-15: no provider double-booking','PASS',ERROR_MESSAGE()); END CATCH;

-- 8. BR-63 composite FK: justify a service with a diagnosis that is not on the same encounter
SELECT TOP 1 @e = EncounterID FROM dbo.ENCOUNTER_SERVICE;
BEGIN TRY BEGIN TRAN;
  INSERT dbo.SERVICE_JUSTIFICATION (EncounterID, LineNumber, ICD10Code)
  SELECT TOP 1 @e, 1, d.ICD10Code FROM dbo.DIAGNOSIS_CODE d
  WHERE NOT EXISTS (SELECT 1 FROM dbo.ENCOUNTER_DIAGNOSIS ed WHERE ed.EncounterID = @e AND ed.ICD10Code = d.ICD10Code);
  ROLLBACK; INSERT @r VALUES ('BR-63: justifying code must be on the encounter','FAIL',NULL);
END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; INSERT @r VALUES ('BR-63: justifying code must be on the encounter','PASS',ERROR_MESSAGE()); END CATCH;

-- 9. BR-54 filtered unique index: a second primary (rank 1) diagnosis
SELECT TOP 1 @e = EncounterID FROM dbo.ENCOUNTER_DIAGNOSIS GROUP BY EncounterID HAVING COUNT(*) >= 2;
BEGIN TRY BEGIN TRAN; UPDATE dbo.ENCOUNTER_DIAGNOSIS SET DiagnosisRank = 1 WHERE EncounterID = @e;
  ROLLBACK; INSERT @r VALUES ('BR-53/54: only one rank-1 diagnosis','FAIL',NULL);
END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; INSERT @r VALUES ('BR-53/54: only one rank-1 diagnosis','PASS',ERROR_MESSAGE()); END CATCH;

-- 10. BR-92 trigger: insurance payment against a Denied claim
SELECT TOP 1 @x = ClaimID, @e = EncounterID FROM dbo.CLAIM WHERE ClaimStatus = 'Denied';
BEGIN TRY BEGIN TRAN;
  INSERT dbo.PAYMENT VALUES ('TEST10', @e, @x, NULL, '2026-11-01', 'Insurance', 'EFT', 50.00, 'E1040');
  ROLLBACK; INSERT @r VALUES ('BR-92: insurance payment needs a Paid claim','FAIL',NULL);
END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; INSERT @r VALUES ('BR-92: insurance payment needs a Paid claim','PASS',ERROR_MESSAGE()); END CATCH;

-- 11. BR-09 trigger: assign a PCP who is not accepting new patients
BEGIN TRY BEGIN TRAN;
  UPDATE dbo.PATIENT SET EmployeeID = (SELECT TOP 1 EmployeeID FROM dbo.PROVIDER WHERE AcceptingNewPatients = 'N')
  WHERE PatientID = (SELECT TOP 1 p.PatientID FROM dbo.PATIENT p JOIN dbo.PROVIDER v ON v.EmployeeID = p.EmployeeID WHERE v.AcceptingNewPatients = 'Y');
  ROLLBACK; INSERT @r VALUES ('BR-09: PCP must be accepting new patients','FAIL',NULL);
END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; INSERT @r VALUES ('BR-09: PCP must be accepting new patients','PASS',ERROR_MESSAGE()); END CATCH;

-- 12. BR-46 trigger: NP collaborating with another NP instead of a physician
BEGIN TRY BEGIN TRAN;
  UPDATE TOP (1) n SET PhysicianEmployeeID = o.EmployeeID FROM dbo.NURSE_PRACTITIONER n JOIN dbo.NURSE_PRACTITIONER o ON o.EmployeeID <> n.EmployeeID;
  ROLLBACK; INSERT @r VALUES ('BR-46: NP collaborates with a physician','FAIL',NULL);
END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; INSERT @r VALUES ('BR-46: NP collaborates with a physician','PASS',ERROR_MESSAGE()); END CATCH;

SELECT Test, Result, LEFT(Message, 150) AS Message FROM @r;
SELECT SUM(CASE WHEN Result = 'PASS' THEN 1 ELSE 0 END) AS Passed, COUNT(*) AS Total FROM @r;
