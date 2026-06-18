import numpy as np
import matplotlib.pyplot as plt
import os
import json
from openai import OpenAI

DOSE_MG = 20.0       
DOSING_INTERVAL = 24 
NUM_DAYS = 14        
SIM_STEP = 0.1       

HALF_LIFE = 30.0     
V_D = 1100.0         
KA = 0.40            
BIOAVAILABILITY = 0.8
MW = 324.39          

KI_NM = 0.89          
FREE_FRACTION = 0.44 

THERAPEUTIC_MIN = 15.0
THERAPEUTIC_MAX = 80.0

time_steps = np.arange(0, NUM_DAYS * 24, SIM_STEP)
num_points = len(time_steps)

ke = np.log(2) / HALF_LIFE

amt_gut = np.zeros(num_points)
amt_plasma = np.zeros(num_points) 

current_gut = 0.0
current_plasma = 0.0

for i, t in enumerate(time_steps):
    if t % DOSING_INTERVAL < SIM_STEP and t < (NUM_DAYS * 24 - 1):
        current_gut += DOSE_MG * BIOAVAILABILITY * 1000 

    d_gut = -KA * current_gut * SIM_STEP
    d_plasma = (KA * current_gut - ke * current_plasma) * SIM_STEP
    
    current_gut += d_gut
    current_plasma += d_plasma
    
    amt_gut[i] = current_gut
    amt_plasma[i] = current_plasma

conc_plasma_ng_ml = amt_plasma / V_D

conc_plasma_nm = (conc_plasma_ng_ml / MW) * 1000
conc_free_nm = conc_plasma_nm * FREE_FRACTION

receptor_occupancy = (conc_free_nm / (conc_free_nm + KI_NM)) * 100

steady_state_peak = np.max(conc_plasma_ng_ml[-int(24/SIM_STEP):])
steady_state_trough = np.min(conc_plasma_ng_ml[-int(24/SIM_STEP):])
avg_occupancy_ss = np.mean(receptor_occupancy[-int(24/SIM_STEP):])
time_in_window = np.sum((conc_plasma_ng_ml >= THERAPEUTIC_MIN) & (conc_plasma_ng_ml <= THERAPEUTIC_MAX)) * SIM_STEP

fig, axs = plt.subplots(3, 1, figsize=(10, 12), sharex=True)

axs[0].plot(time_steps, conc_plasma_ng_ml, color='blue', label='Total Plasma Conc.')
axs[0].axhspan(THERAPEUTIC_MIN, THERAPEUTIC_MAX, color='green', alpha=0.15, label='Therapeutic Window')
axs[0].axhline(THERAPEUTIC_MIN, color='green', linestyle='--', alpha=0.7)
axs[0].axhline(THERAPEUTIC_MAX, color='red', linestyle='--', alpha=0.7)
axs[0].set_ylabel('Plasma Concentration (ng/mL)')
axs[0].set_title('Escitalopram Pharmacokinetic Profile & Therapeutic Window')
axs[0].legend(loc='upper left')
axs[0].grid(True, alpha=0.3)

axs[1].plot(time_steps, conc_plasma_nm, color='purple', label='Total Concentration (nM)')
axs[1].plot(time_steps, conc_free_nm, color='orange', label='Free Concentration (nM) [Target Site]')
axs[1].set_ylabel('Concentration (nM)')
axs[1].set_title('Molar Concentrations: Plasma Fractionation')
axs[1].legend(loc='upper left')
axs[1].grid(True, alpha=0.3)

axs[2].plot(time_steps, receptor_occupancy, color='red', label='SERT Occupancy (%)')
axs[2].axhline(80, color='black', linestyle=':', label='Clinical Target Efficacy threshold (~80%)')
axs[2].set_xlabel('Time (Hours)')
axs[2].set_ylabel('Receptor Occupancy (%)')
axs[2].set_title('Target Receptor Occupancy (SERT) over Time')
axs[2].legend(loc='lower right')
axs[2].grid(True, alpha=0.3)

plt.tight_layout()

simulation_summary = {
    "drug": "Escitalopram",
    "regimen": f"{DOSE_MG}mg once daily for {NUM_DAYS} days",
    "half_life_hours": HALF_LIFE,
    "binding_affinity_ki_nm": KI_NM,
    "plasma_protein_binding_pct": (1 - FREE_FRACTION) * 100,
    "steady_state_peak_ng_ml": round(steady_state_peak, 2),
    "steady_state_trough_ng_ml": round(steady_state_trough, 2),
    "average_steady_state_occupancy_pct": round(avg_occupancy_ss, 2),
    "hours_spent_within_therapeutic_window": round(time_in_window, 1),
    "total_simulation_hours": NUM_DAYS * 24
}

prompt = f"""
You are an expert clinical pharmacologist. Analyze the following simulation dataset for a patient on Escitalopram:

{json.dumps(simulation_summary, indent=2)}

Please provide a concise clinical evaluation:
1. Explain how the drug's half-life impacts the time it takes to reach steady-state.
2. Discuss the relationship between total plasma concentration, free fraction, and receptor occupancy. Why does Escitalopram achieve such high receptor occupancy even at lower overall mass concentrations compared to other SSRIs?
3. Evaluate if the patient is within the safe and effective therapeutic window based on these metrics.
"""

print("\n--- Sending results to AI API for interpretation... ---")

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "YOUR_API_KEY_HERE"))

try:
    response = client.chat.completions.create(
        model="gpt-4o-mini", 
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )
    print("\n### AI Clinical Interpretation ###\n")
    print(response.choices[0].message.content)
except Exception as e:
    print(f"\nAPI Error: Ensure your API key is correctly initialized. Details: {e}")
    print("\nAlternative: Here is the raw payload that would have been evaluated:\n", json.dumps(simulation_summary, indent=4))

plt.show()
