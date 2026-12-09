-- Generated from data/csv/INSURANCE_PLAN.csv
SET NOCOUNT ON;
INSERT INTO dbo.INSURANCE_PLAN (PlanID, PayerID, PlanName, PlanType, PrimaryCareCopay, AnnualDeductible, CoinsuranceRate) VALUES
    ('PL01', 'PY01', 'Original Medicare Part B', 'Medicare FFS', 0, 257, 0.2),
    ('PL02', 'PY02', 'Medicaid Standard Plan', 'Medicaid', 0, 0, 0.0),
    ('PL03', 'PY03', 'Keystone PPO Gold', 'PPO', 25, 1000, 0.2),
    ('PL04', 'PY03', 'Keystone HMO Select', 'HMO', 20, 500, 0.1),
    ('PL05', 'PY04', 'Summit BlueCare PPO', 'PPO', 30, 1500, 0.2),
    ('PL06', 'PY04', 'Summit BlueCare HSA 3200', 'HDHP', 0, 3200, 0.2),
    ('PL07', 'PY05', 'Meridian Mutual EPO', 'EPO', 35, 2000, 0.25),
    ('PL08', 'PY06', 'Northstar Medicare Advantage HMO', 'Medicare Advantage HMO', 10, 0, 0.0),
    ('PL09', 'PY06', 'Northstar Choice PPO', 'PPO', 25, 1250, 0.2),
    ('PL10', 'PY05', 'Meridian Medicare Supplement Plan G', 'Medicare Supplement', 0, 0, 0.0);
DECLARE @n INT = (SELECT COUNT(*) FROM dbo.INSURANCE_PLAN);
PRINT 'INSURANCE_PLAN: ' + CAST(@n AS VARCHAR(10)) + ' rows (expected 10)';
