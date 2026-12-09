"""Step 4: rename foreign keys to match the primary key they reference (v3.pkl -> v4.pkl)."""
import pickle
from dd_v4 import REN
T = pickle.load(open("v3.pkl", "rb"))
for t, m in REN.items():
    T[t] = [{m.get(k, k): v for k, v in r.items()} for r in T[t]]
pickle.dump(T, open("v4.pkl", "wb"))
