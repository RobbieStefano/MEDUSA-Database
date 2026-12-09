-- Generated from data/csv/PAYER.csv
SET NOCOUNT ON;
INSERT INTO dbo.PAYER (PayerID, PayerName, PayerType, ClaimsPhone) VALUES
    ('PY01', 'Medicare Part B', 'Medicare', '(800) 555-0111'),
    ('PY02', 'State Medicaid Program', 'Medicaid', '(800) 555-0122'),
    ('PY03', 'Keystone Health Plans', 'Commercial', '(800) 555-0133'),
    ('PY04', 'Summit BlueCare', 'Commercial', '(800) 555-0144'),
    ('PY05', 'Meridian Mutual Health', 'Commercial', '(800) 555-0155'),
    ('PY06', 'Northstar Health Alliance', 'Commercial / Medicare Advantage', '(800) 555-0166');
DECLARE @n INT = (SELECT COUNT(*) FROM dbo.PAYER);
PRINT 'PAYER: ' + CAST(@n AS VARCHAR(10)) + ' rows (expected 6)';
