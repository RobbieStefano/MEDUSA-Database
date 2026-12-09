-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.ENCOUNTER_SERVICE
(
    EncounterID  VARCHAR(10)  NOT NULL,
    LineNumber   INT          NOT NULL,
    CPTCode      VARCHAR(10)  NOT NULL,                           -- BR-57
    Units        INT          NOT NULL,
    -- ChargeAmount is derived (BR-61): see dbo.vw_ENCOUNTER_SERVICE_CHARGE
    CONSTRAINT PK_ENCOUNTER_SERVICE PRIMARY KEY (EncounterID, LineNumber),
    CONSTRAINT FK_ENCOUNTER_SERVICE_ENCOUNTER FOREIGN KEY (EncounterID) REFERENCES dbo.ENCOUNTER (EncounterID),
    CONSTRAINT FK_ENCOUNTER_SERVICE_PROCEDURE_CODE FOREIGN KEY (CPTCode) REFERENCES dbo.PROCEDURE_CODE (CPTCode),
    CONSTRAINT CK_ENCOUNTER_SERVICE_LineNumber CHECK (LineNumber > 0),                         -- BR-59
    CONSTRAINT CK_ENCOUNTER_SERVICE_Units CHECK (Units > 0)                                    -- BR-60
);
