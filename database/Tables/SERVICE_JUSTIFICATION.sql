-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.SERVICE_JUSTIFICATION
(
    EncounterID  VARCHAR(10)  NOT NULL,
    LineNumber   INT          NOT NULL,
    ICD10Code    VARCHAR(10)  NOT NULL,
    CONSTRAINT PK_SERVICE_JUSTIFICATION PRIMARY KEY (EncounterID, LineNumber, ICD10Code),
    CONSTRAINT FK_SERVICE_JUSTIFICATION_ENCOUNTER_SERVICE FOREIGN KEY (EncounterID, LineNumber)
        REFERENCES dbo.ENCOUNTER_SERVICE (EncounterID, LineNumber),                             -- BR-62
    CONSTRAINT FK_SERVICE_JUSTIFICATION_ENCOUNTER_DIAGNOSIS FOREIGN KEY (EncounterID, ICD10Code)
        REFERENCES dbo.ENCOUNTER_DIAGNOSIS (EncounterID, ICD10Code)                             -- BR-63 code must be on the same encounter
);
