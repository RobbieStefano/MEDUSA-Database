-- Generated from data/csv/PROCEDURE_CODE.csv
SET NOCOUNT ON;
INSERT INTO dbo.PROCEDURE_CODE (CPTCode, Description, Category, StandardFee) VALUES
    ('99203', 'Office visit, new patient, low complexity', 'E/M - New Patient', 165),
    ('99204', 'Office visit, new patient, moderate complexity', 'E/M - New Patient', 245),
    ('99212', 'Office visit, established patient, straightforward', 'E/M - Established', 95),
    ('99213', 'Office visit, established patient, low complexity', 'E/M - Established', 150),
    ('99214', 'Office visit, established patient, moderate complexity', 'E/M - Established', 220),
    ('99215', 'Office visit, established patient, high complexity', 'E/M - Established', 300),
    ('99385', 'Preventive visit, new patient, age 18-39', 'Preventive', 240),
    ('99391', 'Preventive visit, established, infant under 1 year', 'Preventive', 180),
    ('99392', 'Preventive visit, established, age 1-4', 'Preventive', 190),
    ('99393', 'Preventive visit, established, age 5-11', 'Preventive', 190),
    ('99394', 'Preventive visit, established, age 12-17', 'Preventive', 205),
    ('99395', 'Preventive visit, established, age 18-39', 'Preventive', 215),
    ('99396', 'Preventive visit, established, age 40-64', 'Preventive', 230),
    ('99397', 'Preventive visit, established, age 65+', 'Preventive', 245),
    ('90471', 'Immunization administration, first vaccine', 'Immunization', 30),
    ('90686', 'Influenza vaccine, quadrivalent, preservative free', 'Immunization', 42),
    ('90715', 'Tdap vaccine, age 7 and older', 'Immunization', 65),
    ('36415', 'Routine venipuncture', 'Laboratory', 18),
    ('83036', 'Hemoglobin A1c', 'Laboratory', 40),
    ('85025', 'Complete blood count with automated differential', 'Laboratory', 28),
    ('81002', 'Urinalysis, non-automated, without microscopy', 'Laboratory', 15),
    ('87880', 'Rapid strep A antigen test', 'Laboratory', 32),
    ('71046', 'Chest X-ray, 2 views', 'Imaging', 120),
    ('73610', 'Ankle X-ray, 3 views', 'Imaging', 110),
    ('73562', 'Knee X-ray, 3 views', 'Imaging', 115),
    ('93000', 'Electrocardiogram, complete with interpretation', 'Cardiology', 75),
    ('10060', 'Incision and drainage of abscess, simple', 'Procedure', 260),
    ('69210', 'Removal of impacted cerumen, instrumentation', 'Procedure', 95),
    ('17110', 'Destruction of benign lesions (warts), up to 14', 'Procedure', 180);
DECLARE @n INT = (SELECT COUNT(*) FROM dbo.PROCEDURE_CODE);
PRINT 'PROCEDURE_CODE: ' + CAST(@n AS VARCHAR(10)) + ' rows (expected 29)';
