-- Row counts, constraint re-check and rule exceptions after loading.
SET NOCOUNT ON;
SELECT t.name AS TableName, SUM(p.rows) AS RowCnt
FROM sys.tables AS t JOIN sys.partitions AS p ON p.object_id = t.object_id AND p.index_id IN (0, 1)
GROUP BY t.name ORDER BY t.name;

-- Re-validate every FOREIGN KEY and CHECK constraint against all rows (no output = no violations)
DBCC CHECKCONSTRAINTS WITH ALL_CONSTRAINTS, NO_INFOMSGS;

SELECT COUNT(*) AS UntrustedConstraints
FROM (SELECT is_not_trusted FROM sys.foreign_keys UNION ALL SELECT is_not_trusted FROM sys.check_constraints) AS c
WHERE c.is_not_trusted = 1;

-- Time-based rules (BR-54, BR-65, BR-75, BR-91) as of today
SELECT RuleID, COUNT(*) AS Exceptions FROM dbo.vw_RULE_EXCEPTIONS GROUP BY RuleID;
