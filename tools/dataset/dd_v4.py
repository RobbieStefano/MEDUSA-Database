import dd_v3
REN={"PATIENT":{"PreferredLocationID":"LocationID","PCPProviderID":"EmployeeID"},
 "PAYMENT":{"ReceivedByEmployeeID":"EmployeeID"},
 "APPOINTMENT":{"ProviderID":"ProviderEmployeeID","ScheduledByID":"SchedulerEmployeeID"},
 "ENCOUNTER":{"ProviderID":"ProviderEmployeeID","CheckedInByID":"CheckInEmployeeID","VitalsTakenByID":"VitalsEmployeeID"},
 "EMPLOYEE":{"SupervisorID":"SupervisorEmployeeID"},
 "NURSE_PRACTITIONER":{"CollaboratingPhysicianID":"PhysicianEmployeeID"},
 "PHYSICIAN_ASSISTANT":{"CollaboratingPhysicianID":"PhysicianEmployeeID"}}
DD={t:{REN.get(t,{}).get(c,c):v for c,v in cols.items()} for t,cols in dd_v3.DD.items()}
DD["EMPLOYEE"]["SupervisorEmployeeID"]=("Text","FK","EMPLOYEE.EmployeeID","Optional supervisor; never equal to the row's own EmployeeID (BR-04 to BR-06)")
GROUPS, TABLE_DESC = dd_v3.GROUPS, dd_v3.TABLE_DESC
TXT=[("PATIENT.PCPProviderID","PATIENT.EmployeeID"),("PATIENT.PreferredLocationID","PATIENT.LocationID"),("APPOINTMENT.ScheduledByID","APPOINTMENT.SchedulerEmployeeID"),
 ("APPOINTMENT.ProviderID","APPOINTMENT.ProviderEmployeeID"),("ENCOUNTER.CheckedInByID","ENCOUNTER.CheckInEmployeeID"),
 ("ENCOUNTER.VitalsTakenByID","ENCOUNTER.VitalsEmployeeID"),("ENCOUNTER.ProviderID","ENCOUNTER.ProviderEmployeeID"),
 ("PAYMENT.ReceivedByEmployeeID","PAYMENT.EmployeeID"),("EMPLOYEE.SupervisorID","EMPLOYEE.SupervisorEmployeeID"),
 ("SupervisorID <> EmployeeID","SupervisorEmployeeID <> EmployeeID"),("CollaboratingPhysicianID","PhysicianEmployeeID"),
 ("EMPLOYEE.SupervisorID","EMPLOYEE.SupervisorEmployeeID")]
def fix(x):
    for a,b in TXT: x=x.replace(a,b)
    return x
BR=[tuple(fix(c) for c in r) for r in dd_v3.BR]
HOOKS=[fix(h) for h in dd_v3.HOOKS]
NOTES=dd_v3.NOTES+["Foreign keys use the same name as the primary key they reference (e.g. PATIENT.LocationID -> LOCATION.LocationID, PAYMENT.EmployeeID -> EMPLOYEE.EmployeeID). Only where two keys in one table would clash is a role added in front: SupervisorEmployeeID, ProviderEmployeeID, SchedulerEmployeeID, CheckInEmployeeID, VitalsEmployeeID, PhysicianEmployeeID."]
