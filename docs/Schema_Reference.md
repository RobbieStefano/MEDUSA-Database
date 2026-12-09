# MEDUSA schema reference

Generated from the data dictionary in `tools/dataset/dd_v5.py`. PK = primary key, FK = foreign key. Use it as the checklist when writing the SQL DDL.

## Practice

### LOCATION

The two clinic sites (BR-01, BR-10, BR-11, BR-39).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| LocationID | Text | PK |  | Unique, required site code (BR-39) |
| LocationName | Text |  |  | Site name |
| Street | Text |  |  | Street address |
| City | Text |  |  | City |
| State | Text |  |  | State |
| Zip | Text |  |  | ZIP code |
| Phone | Text |  |  | Main phone number |
| WeekdayHours | Text |  |  | Required weekday opening hours (BR-39) |
| SaturdayHours | Text |  |  | Optional; blank = closed on Saturdays (BR-39) |

### EMPLOYEE

All 50 current employees; EmployeeType places each in exactly one subtype (BR-01 to BR-06).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| EmployeeID | Text | PK |  | Unique, required, never changes (BR-24); supertype of PROVIDER |
| FirstName | Text |  |  | First name |
| LastName | Text |  |  | Last name |
| JobTitle | Text |  |  | Job title |
| EmployeeType | Text |  |  | Subtype discriminator: Provider, Clinical Staff or Administrative (BR-03) |
| HireDate | Date |  |  | Required (BR-25) |
| LocationID | Text | FK | LOCATION.LocationID | Required: the one location the employee works at (BR-01, BR-02) |
| SupervisorEmployeeID | Text | FK | EMPLOYEE.EmployeeID | Optional supervisor; never equal to the row's own EmployeeID (BR-04 to BR-06) |

### PROVIDER

Subtype of EMPLOYEE for physicians, NPs and PAs (BR-07 to BR-09, BR-26, BR-40).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| EmployeeID | Text | PK/FK | EMPLOYEE.EmployeeID | Provider subtype of EMPLOYEE |
| ProviderType | Text |  |  | Subtype discriminator: Physician, Nurse Practitioner or Physician Assistant (BR-40) |
| Specialty | Text |  |  | Family Medicine, Internal Medicine or Pediatrics |
| NPI | Text |  |  | Required and unique National Provider Identifier, mock (BR-26) |
| AcceptingNewPatients | Y/N |  |  | Must be Y for a provider to be assigned as a PCP (BR-09) |

### NURSE_PRACTITIONER

Subtype of PROVIDER with its certification and collaborating physician (BR-42, BR-44 to BR-46).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| EmployeeID | Text | PK/FK | PROVIDER.EmployeeID | Nurse practitioner subtype of PROVIDER (BR-42) |
| PhysicianEmployeeID | Text | FK | PROVIDER.EmployeeID | Required: exactly one collaborating physician (BR-46) |
| NPCertification | Text |  |  | Required NP board certification (FNP-C, FNP-BC, CPNP-PC, AGPCNP-BC) |
| CertifyingBody | Text |  |  | Required: AANPCB, ANCC or PNCB |
| RNLicenseNo | Text |  |  | Required state RN license number, mock |
| CertExpirationDate | Date |  |  | Required; after it passes the NP may not see patients (BR-44) |

### PHYSICIAN_ASSISTANT

Subtype of PROVIDER with its certification and collaborating physician (BR-43, BR-44, BR-47, BR-48).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| EmployeeID | Text | PK/FK | PROVIDER.EmployeeID | Physician assistant subtype of PROVIDER (BR-43) |
| PhysicianEmployeeID | Text | FK | PROVIDER.EmployeeID | Required: exactly one collaborating physician (BR-48) |
| NCCPACertNo | Text |  |  | Required NCCPA (PA-C) certification number, mock |
| PALicenseNo | Text |  |  | Required state PA license number, mock |
| CertExpirationDate | Date |  |  | Required; after it passes the PA may not see patients (BR-44) |

## Patients

### PATIENT

Registered patients with their PCP and preferred location (BR-07 to BR-10, BR-27 to BR-29).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| PatientID | Text | PK |  | Unique, required medical record number (BR-24) |
| FirstName | Text |  |  | First name |
| LastName | Text |  |  | Last name |
| DateOfBirth | Date |  |  | Required; earlier than today (BR-27) |
| Sex | Text |  |  | F or M |
| Phone | Text |  |  | Phone (555-01xx fictional range); Phone or Email required (BR-29) |
| Email | Text |  |  | Email (example.com); Phone or Email required (BR-29) |
| Street | Text |  |  | Street address |
| City | Text |  |  | City |
| State | Text |  |  | State |
| Zip | Text |  |  | ZIP code |
| LocationID | Text | FK | LOCATION.LocationID | Required preferred location (BR-10) |
| EmployeeID | Text | FK | PROVIDER.EmployeeID | Required primary care provider, accepting new patients (BR-07 to BR-09) |
| RegistrationDate | Date |  |  | Required, set once at registration (BR-28) |
| IsNewPatient | Y/N |  |  | Subtype flag: Y when the patient is a NEW_PATIENT (BR-64, BR-65) |
| IsChronicCare | Y/N |  |  | Subtype flag: Y when the patient is a CHRONIC_CARE_PATIENT (BR-64, BR-68) |

### NEW_PATIENT

Subtype of PATIENT: registered within the last 12 months (BR-64 to BR-67).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| PatientID | Text | PK/FK | PATIENT.PatientID | Subtype of PATIENT: registered within the last 12 months (BR-65) |
| FirstVisitDate | Date |  |  | Date of the first completed encounter; blank until it happens (BR-66) |
| ReferralSource | Text |  |  | Required: how the patient found MEDUSA (BR-66) |

### CHRONIC_CARE_PATIENT

Subtype of PATIENT with a chronic-care plan and follow-up interval (BR-68 to BR-72).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| PatientID | Text | PK/FK | PATIENT.PatientID | Subtype of PATIENT on a chronic-care plan (BR-68) |
| ICD10Code | Text | FK | DIAGNOSIS_CODE.ICD10Code | Required primary chronic condition; code must have IsChronic = Y (BR-69) |
| CarePlanStartDate | Date |  |  | Required; not before RegistrationDate (BR-70) |
| FollowUpIntervalWeeks | Integer |  |  | Required positive whole number; drives the overdue follow-up check (BR-70, BR-72) |

## Scheduling and visits

### APPOINTMENT

Every booking: channel, status, no-shows, cancellations and future visits (BR-11 to BR-16, BR-30 to BR-33, BR-73 to BR-76).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| AppointmentID | Text | PK |  | Unique, required (BR-24) |
| PatientID | Text | FK | PATIENT.PatientID | Required: booked for exactly one patient (BR-14) |
| ProviderEmployeeID | Text | FK | PROVIDER.EmployeeID | Provider the patient will see; no overlapping bookings (BR-13, BR-15) |
| LocationID | Text | FK | LOCATION.LocationID | Required hosting location; must fall within its hours (BR-11, BR-16) |
| SchedulerEmployeeID | Text | FK | EMPLOYEE.EmployeeID | Required administrative staff member who scheduled it (BR-12) |
| BookedDate | Date |  |  | Date booked; on or before ScheduledStart (BR-33) |
| BookingChannel | Text |  |  | Required: Phone, Patient Portal or Front Desk (BR-73) |
| ScheduledStart | Date-time |  |  | Scheduled start |
| DurationMin | Integer |  |  | Booked length in minutes, > 0 (BR-32) |
| VisitType | Text |  |  | Wellness, Chronic Care, Acute, New Patient or Procedure |
| ReasonForVisit | Text |  |  | Reason given when booking |
| AppointmentStatus | Text |  |  | Required: Scheduled, Completed, No-Show or Cancelled (BR-30, BR-75, BR-76) |
| CancellationReason | Text |  |  | Required when Cancelled, blank otherwise (BR-31) |

### ENCOUNTER

The visit itself: check-in, rooming and vitals, provider, checkout (BR-17 to BR-21, BR-34 to BR-37).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| EncounterID | Text | PK |  | Unique, required (BR-24) |
| AppointmentID | Text | FK | APPOINTMENT.AppointmentID | Required: the appointment it resulted from (BR-18) |
| PatientID | Text | FK | PATIENT.PatientID | Required: the patient seen (BR-17) |
| ProviderEmployeeID | Text | FK | PROVIDER.EmployeeID | Required: the provider who attended (BR-20) |
| CheckInEmployeeID | Text | FK | EMPLOYEE.EmployeeID | Required administrative staff member who checked the patient in (BR-19) |
| VitalsEmployeeID | Text | FK | EMPLOYEE.EmployeeID | Optional clinical staff member who took vitals (BR-21) |
| InsuranceVerified | Y/N |  |  | Required: coverage confirmed at check-in (BR-82) |
| CheckInTime | Date-time |  |  | Check-in; before RoomedTime (BR-34) |
| RoomedTime | Date-time |  |  | Placed in room; before CheckOutTime (BR-34) |
| CheckOutTime | Date-time |  |  | Checkout; only when EncounterStatus = Complete (BR-35) |
| HeightIn | Decimal |  |  | Vitals: height (inches) (BR-36) |
| WeightLb | Decimal |  |  | Vitals: weight (pounds) |
| BPSystolic | Integer |  |  | Vitals: systolic BP |
| BPDiastolic | Integer |  |  | Vitals: diastolic BP |
| HeartRate | Integer |  |  | Vitals: beats per minute |
| TempF | Decimal |  |  | Vitals: temperature (F) |
| ChiefComplaint | Text |  |  | Reason recorded at rooming |
| EncounterStatus | Text |  |  | Complete or In Progress |
| FollowUpWeeks | Integer |  |  | Optional; positive whole number when entered (BR-37) |

### ENCOUNTER_DIAGNOSIS

Diagnoses recorded for each encounter (BR-51 to BR-55).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| EncounterID | Text | PK/FK | ENCOUNTER.EncounterID | Encounter (composite key part 1) (BR-52) |
| ICD10Code | Text | PK/FK | DIAGNOSIS_CODE.ICD10Code | Diagnosis (composite key part 2); not repeated on one encounter (BR-51, BR-55) |
| DiagnosisRank | Integer |  |  | Required positive rank, unique per encounter; exactly one rank 1 = primary (BR-53, BR-54) |

### ENCOUNTER_SERVICE

Services billed on each encounter (BR-57 to BR-61).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| EncounterID | Text | PK/FK | ENCOUNTER.EncounterID | Encounter (composite key part 1) (BR-58) |
| LineNumber | Integer | PK |  | Positive, unique within the encounter (BR-59) |
| CPTCode | Text | FK | PROCEDURE_CODE.CPTCode | Required: billed under exactly one procedure code (BR-57) |
| Units | Integer |  |  | Required positive whole number (BR-60) |
| ChargeAmount | Currency |  |  | Derived: Units x StandardFee, never typed in (BR-61) |

### SERVICE_JUSTIFICATION

Which diagnoses justify each service line: the M:N 'Justifies' relationship (BR-62, BR-63).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| EncounterID | Text | PK/FK | ENCOUNTER_SERVICE.EncounterID | Service line (composite key part 1) |
| LineNumber | Integer | PK/FK | ENCOUNTER_SERVICE.LineNumber | Service line (composite key part 2) |
| ICD10Code | Text | PK/FK | DIAGNOSIS_CODE.ICD10Code | Justifying diagnosis; must also be on the same encounter (BR-62, BR-63) |

## Insurance

### PAYER

Insurance companies and government payers MEDUSA bills (BR-77, BR-78).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| PayerID | Text | PK |  | Unique, required (BR-78) |
| PayerName | Text |  |  | Required |
| PayerType | Text |  |  | Required: Medicare, Medicaid, Commercial, ... |
| ClaimsPhone | Text |  |  | Claims phone (555 fictional range) |

### INSURANCE_PLAN

Plans offered by each payer, with copay, deductible and coinsurance (BR-77, BR-78).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| PlanID | Text | PK |  | Unique, required (BR-78) |
| PayerID | Text | FK | PAYER.PayerID | Required: offered by exactly one payer (BR-77) |
| PlanName | Text |  |  | Required |
| PlanType | Text |  |  | Required: PPO, HMO, EPO, HDHP, Medicare FFS, ... |
| PrimaryCareCopay | Currency |  |  | Not negative (BR-78) |
| AnnualDeductible | Currency |  |  | Not negative (BR-78) |
| CoinsuranceRate | Percent |  |  | Between 0% and 100% (BR-78) |

### PATIENT_INSURANCE

Each patient's policies: which plan, member ID, primary/secondary, dates (BR-79 to BR-81).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| PolicyID | Text | PK |  | Unique, required |
| PatientID | Text | FK | PATIENT.PatientID | Required: the insured patient (BR-79) |
| PlanID | Text | FK | INSURANCE_PLAN.PlanID | Required: the plan (BR-79) |
| MemberID | Text |  |  | Required member number, mock (BR-80) |
| GroupNumber | Text |  |  | Optional group number |
| CoverageRank | Text |  |  | Required: Primary or Secondary; one active per rank (BR-80, BR-81) |
| SubscriberRelationship | Text |  |  | Required: Self, Spouse or Child of Subscriber (BR-80) |
| EffectiveDate | Date |  |  | Required (BR-80) |
| TerminationDate | Date |  |  | Optional; after EffectiveDate; blank = active (BR-80) |

## Claims and billing

### CLAIM

Claims submitted to insurers for an encounter, and how they were adjudicated (BR-83 to BR-89).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| ClaimID | Text | PK |  | Unique, required |
| EncounterID | Text | FK | ENCOUNTER.EncounterID | Required: the encounter billed (BR-83) |
| PolicyID | Text | FK | PATIENT_INSURANCE.PolicyID | Required: policy billed; same patient as the encounter (BR-83, BR-84) |
| EmployeeID | Text | FK | EMPLOYEE.EmployeeID | Administrative staff member who submitted it; blank while Ready to Submit (BR-85) |
| ClaimSequence | Text |  |  | Primary or Secondary; matches the policy's CoverageRank (BR-84) |
| SubmissionDate | Date |  |  | On or after the encounter date (BR-86) |
| TotalBilled | Currency |  |  | Derived: sum of the encounter's ChargeAmount (BR-87) |
| AllowedAmount | Currency |  |  | Set at adjudication; = InsurerPaidAmount + PatientResponsibility when Paid (BR-88) |
| InsurerPaidAmount | Currency |  |  | Set at adjudication (BR-88) |
| PatientResponsibility | Currency |  |  | Set at adjudication (BR-88) |
| ClaimStatus | Text |  |  | Required: Ready to Submit, Pending, Paid or Denied (BR-86) |
| DenialReason | Text |  |  | Required when Denied, blank otherwise (BR-89) |
| AdjudicationDate | Date |  |  | Required when Paid or Denied; on or after SubmissionDate (BR-86) |

### PATIENT_STATEMENT

Bills sent to the patient for the balance left after insurance (BR-90, BR-91).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| StatementID | Text | PK |  | Unique, required |
| EncounterID | Text | FK | ENCOUNTER.EncounterID | Required: the encounter billed to the patient (BR-90) |
| StatementDate | Date |  |  | On or after the encounter date (BR-91) |
| AmountDue | Currency |  |  | Greater than zero (BR-91) |
| DueDate | Date |  |  | After StatementDate (BR-91) |
| StatementStatus | Text |  |  | Sent, Partially Paid, Paid or Overdue (BR-91) |

### PAYMENT

Copays, self-pay, statement and insurance payments against an encounter (BR-22, BR-23, BR-92 to BR-94).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| PaymentID | Text | PK |  | Unique, required (BR-24) |
| EncounterID | Text | FK | ENCOUNTER.EncounterID | Required: the encounter paid against (BR-22) |
| ClaimID | Text | FK | CLAIM.ClaimID | Required for Insurance payments, blank for Patient payments (BR-92) |
| StatementID | Text | FK | PATIENT_STATEMENT.StatementID | Optional: the statement a Patient payment applies to (BR-93) |
| PaymentDate | Date |  |  | Not in the future (BR-38) |
| PaymentSource | Text |  |  | Required: Patient or Insurance (BR-92) |
| PaymentMethod | Text |  |  | Required: Card, HSA/FSA Card, Cash, Check, Online or EFT (BR-94) |
| Amount | Currency |  |  | Greater than zero (BR-38) |
| EmployeeID | Text | FK | EMPLOYEE.EmployeeID | Required administrative staff member who received or posted it (BR-23) |

## Reference codes

### DIAGNOSIS_CODE

ICD-10 diagnosis codes used in this sample (BR-50).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| ICD10Code | Text | PK |  | Required, unique ICD-10-CM code (BR-50) |
| Description | Text |  |  | Required |
| Category | Text |  |  | Required: Preventive, Chronic, Acute or Procedural |
| IsChronic | Y/N |  |  | Required, Y or N (BR-50) |

### PROCEDURE_CODE

CPT service codes with the clinic's standard fee (BR-56).

| Column | Type | Key | References | Rule / note |
|---|---|---|---|---|
| CPTCode | Text | PK |  | Required, unique CPT code (BR-56) |
| Description | Text |  |  | Required |
| Category | Text |  |  | Required |
| StandardFee | Currency |  |  | Required, not negative; mock fee schedule (BR-56) |
