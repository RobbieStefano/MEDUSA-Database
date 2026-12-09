-- BR-72: a chronic-care patient is overdue when more than FollowUpIntervalWeeks have passed since the last
-- completed encounter (or CarePlanStartDate) and no future appointment is Scheduled.
CREATE VIEW dbo.vw_CHRONIC_CARE_FOLLOWUP
AS
SELECT cc.PatientID, p.FirstName, p.LastName, cc.ICD10Code, dc.Description AS PrimaryCondition,
       cc.FollowUpIntervalWeeks, lv.LastVisitDate,
       DATEADD(WEEK, cc.FollowUpIntervalWeeks, COALESCE(lv.LastVisitDate, cc.CarePlanStartDate)) AS FollowUpDueDate,
       na.NextScheduled,
       CASE WHEN na.NextScheduled IS NULL
             AND DATEADD(WEEK, cc.FollowUpIntervalWeeks, COALESCE(lv.LastVisitDate, cc.CarePlanStartDate)) < CAST(GETDATE() AS DATE)
            THEN 'Y' ELSE 'N' END AS IsOverdue
FROM dbo.CHRONIC_CARE_PATIENT AS cc
JOIN dbo.PATIENT AS p ON p.PatientID = cc.PatientID
JOIN dbo.DIAGNOSIS_CODE AS dc ON dc.ICD10Code = cc.ICD10Code
OUTER APPLY (SELECT MAX(CAST(e.CheckInTime AS DATE)) AS LastVisitDate
             FROM dbo.ENCOUNTER AS e WHERE e.PatientID = cc.PatientID AND e.EncounterStatus = 'Complete') AS lv
OUTER APPLY (SELECT MIN(a.ScheduledStart) AS NextScheduled
             FROM dbo.APPOINTMENT AS a
             WHERE a.PatientID = cc.PatientID AND a.AppointmentStatus = 'Scheduled' AND a.ScheduledStart >= GETDATE()) AS na;
