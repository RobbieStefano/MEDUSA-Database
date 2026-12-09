-- Generated from data/csv/NURSE_PRACTITIONER.csv
SET NOCOUNT ON;
INSERT INTO dbo.NURSE_PRACTITIONER (EmployeeID, PhysicianEmployeeID, NPCertification, CertifyingBody, RNLicenseNo, CertExpirationDate) VALUES
    ('E1015', 'E1003', 'FNP-C', 'AANPCB', 'RN.441737', '2028-05-28'),
    ('E1016', 'E1005', 'FNP-C', 'AANPCB', 'RN.478782', '2027-10-28'),
    ('E1017', 'E1013', 'CPNP-PC', 'PNCB', 'RN.452462', '2028-02-28'),
    ('E1018', 'E1009', 'AGPCNP-BC', 'ANCC', 'RN.325540', '2028-06-28');
DECLARE @n INT = (SELECT COUNT(*) FROM dbo.NURSE_PRACTITIONER);
PRINT 'NURSE_PRACTITIONER: ' + CAST(@n AS VARCHAR(10)) + ' rows (expected 4)';
