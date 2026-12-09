-- Generated from data/csv/NEW_PATIENT.csv
SET NOCOUNT ON;
INSERT INTO dbo.NEW_PATIENT (PatientID, FirstVisitDate, ReferralSource) VALUES
    ('P10019', '2026-03-12', 'Clinic website'),
    ('P10026', '2026-11-09', 'Insurance directory'),
    ('P10032', '2026-05-27', 'Family or friend'),
    ('P10052', '2026-02-24', 'Insurance directory'),
    ('P10057', '2026-03-13', 'Insurance directory'),
    ('P10061', '2026-10-02', 'Walk-in'),
    ('P10066', '2026-03-03', 'Clinic website'),
    ('P10072', NULL, 'Physician referral'),
    ('P10087', NULL, 'Family or friend'),
    ('P10089', '2026-07-30', 'Physician referral'),
    ('P10111', '2026-06-04', 'Physician referral'),
    ('P10141', '2026-05-06', 'Insurance directory'),
    ('P10155', '2026-06-26', 'Physician referral'),
    ('P10170', '2026-05-25', 'Clinic website'),
    ('P10173', '2026-02-09', 'Walk-in'),
    ('P10176', '2026-08-11', 'Family or friend'),
    ('P10237', '2026-05-05', 'Insurance directory'),
    ('P10238', '2026-03-21', 'Clinic website'),
    ('P10258', '2026-10-19', 'Clinic website'),
    ('P10259', '2026-03-12', 'Family or friend'),
    ('P10265', '2026-06-02', 'Insurance directory'),
    ('P10266', '2026-07-29', 'Insurance directory'),
    ('P10271', '2026-05-07', 'Physician referral');
DECLARE @n INT = (SELECT COUNT(*) FROM dbo.NEW_PATIENT);
PRINT 'NEW_PATIENT: ' + CAST(@n AS VARCHAR(10)) + ' rows (expected 23)';
