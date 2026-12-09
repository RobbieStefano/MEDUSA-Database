-- Generated from data/csv/PROVIDER.csv
SET NOCOUNT ON;
INSERT INTO dbo.PROVIDER (EmployeeID, ProviderType, Specialty, NPI, AcceptingNewPatients) VALUES
    ('E1001', 'Physician', 'Family Medicine', '1932448452', 'N'),
    ('E1002', 'Physician', 'Family Medicine', '1097658280', 'Y'),
    ('E1003', 'Physician', 'Family Medicine', '1201805154', 'Y'),
    ('E1004', 'Physician', 'Family Medicine', '1932157116', 'Y'),
    ('E1005', 'Physician', 'Family Medicine', '1577188357', 'Y'),
    ('E1006', 'Physician', 'Family Medicine', '1174432568', 'N'),
    ('E1007', 'Physician', 'Internal Medicine', '1765237355', 'Y'),
    ('E1008', 'Physician', 'Internal Medicine', '1792645154', 'Y'),
    ('E1009', 'Physician', 'Internal Medicine', '1435281449', 'Y'),
    ('E1010', 'Physician', 'Internal Medicine', '1856517883', 'Y'),
    ('E1011', 'Physician', 'Pediatrics', '1062048425', 'N'),
    ('E1012', 'Physician', 'Pediatrics', '1750031450', 'Y'),
    ('E1013', 'Physician', 'Pediatrics', '1951838012', 'N'),
    ('E1014', 'Physician', 'Pediatrics', '1392419689', 'Y'),
    ('E1015', 'Nurse Practitioner', 'Family Medicine', '1602883755', 'Y'),
    ('E1016', 'Nurse Practitioner', 'Family Medicine', '1475407207', 'N'),
    ('E1017', 'Nurse Practitioner', 'Pediatrics', '1735486439', 'N'),
    ('E1018', 'Nurse Practitioner', 'Internal Medicine', '1884791889', 'Y'),
    ('E1019', 'Physician Assistant', 'Family Medicine', '1552182488', 'N'),
    ('E1020', 'Physician Assistant', 'Family Medicine', '1307336882', 'Y');
DECLARE @n INT = (SELECT COUNT(*) FROM dbo.PROVIDER);
PRINT 'PROVIDER: ' + CAST(@n AS VARCHAR(10)) + ' rows (expected 20)';
