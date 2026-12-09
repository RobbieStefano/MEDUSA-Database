-- Generated from tools/sql/ddl_tables.py
CREATE TABLE dbo.EMPLOYEE
(
    EmployeeID            VARCHAR(10)  NOT NULL,
    FirstName             VARCHAR(50)  NOT NULL,
    LastName              VARCHAR(50)  NOT NULL,
    JobTitle              VARCHAR(50)  NOT NULL,
    EmployeeType          VARCHAR(20)  NOT NULL,
    HireDate              DATE         NOT NULL,                  -- BR-25
    LocationID            VARCHAR(10)  NOT NULL,                  -- BR-01/02
    SupervisorEmployeeID  VARCHAR(10)  NULL,                      -- BR-04/05
    CONSTRAINT PK_EMPLOYEE PRIMARY KEY (EmployeeID),
    CONSTRAINT FK_EMPLOYEE_LOCATION FOREIGN KEY (LocationID) REFERENCES dbo.LOCATION (LocationID),
    CONSTRAINT FK_EMPLOYEE_Supervisor FOREIGN KEY (SupervisorEmployeeID) REFERENCES dbo.EMPLOYEE (EmployeeID),
    CONSTRAINT CK_EMPLOYEE_EmployeeType CHECK (EmployeeType IN ('Provider','Clinical Staff','Administrative')),   -- BR-03
    CONSTRAINT CK_EMPLOYEE_NotOwnSupervisor CHECK (SupervisorEmployeeID IS NULL OR SupervisorEmployeeID <> EmployeeID)  -- BR-06
);
