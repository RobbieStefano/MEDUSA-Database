-- Generated from data/csv/LOCATION.csv
SET NOCOUNT ON;
INSERT INTO dbo.LOCATION (LocationID, LocationName, Street, City, State, Zip, Phone, WeekdayHours, SaturdayHours) VALUES
    ('L01', 'MEDUSA Main Clinic', '1200 Harborview Pkwy', 'Riverbend', 'OH', '44812', '(330) 555-0100', 'Mon-Fri 08:00-17:00', NULL),
    ('L02', 'MEDUSA Westside Satellite', '455 Maple Grove Rd', 'Oakmont', 'OH', '44815', '(330) 555-0150', 'Mon-Fri 10:00-20:00', 'Sat 09:00-13:00');
DECLARE @n INT = (SELECT COUNT(*) FROM dbo.LOCATION);
PRINT 'LOCATION: ' + CAST(@n AS VARCHAR(10)) + ' rows (expected 2)';
