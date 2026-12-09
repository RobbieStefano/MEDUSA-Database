import pickle, random
def maps():
    random.seed(536)
    T = pickle.load(open("data.pkl", "rb"))
    appt_pats = sorted({a["PatientID"] for a in T["APPOINTMENT"]})
    pats = set(random.sample(appt_pats, 100))
    APPT = [a for a in T["APPOINTMENT"] if a["PatientID"] in pats]
    appt_ids = {a["AppointmentID"] for a in APPT}
    ENC = [e for e in T["ENCOUNTER"] if e["AppointmentID"] in appt_ids]
    amap = {a["AppointmentID"]: f"A{i:04d}" for i, a in enumerate(sorted(APPT, key=lambda a: a["ScheduledStart"]), 1)}
    emap = {}; appt_of = {e["AppointmentID"]: e for e in ENC}
    for a in sorted(APPT, key=lambda a: a["ScheduledStart"]):
        if a["AppointmentID"] in appt_of:
            emap[appt_of[a["AppointmentID"]]["EncounterID"]] = f"ENC{len(emap)+1:04d}"
    return T, pats, amap, emap
