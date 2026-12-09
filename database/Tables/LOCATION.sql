-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.LOCATION
(
    LocationID      VARCHAR(10)   NOT NULL,
    LocationName    VARCHAR(50)   NOT NULL,
    Street          VARCHAR(50)   NOT NULL,
    City            VARCHAR(50)   NOT NULL,
    State           CHAR(2)       NOT NULL,
    Zip             VARCHAR(10)   NOT NULL,
    Phone           VARCHAR(20)   NOT NULL,
    WeekdayHours    VARCHAR(30)   NOT NULL,   -- BR-39 required
    SaturdayHours   VARCHAR(30)   NULL,       -- BR-39 blank = closed Saturdays
    CONSTRAINT PK_LOCATION PRIMARY KEY (LocationID)
);
