import numpy as np
import matplotlib.pyplot as plt
import os
import json
from openai import OpenAI

DOSE_MG = 600.0
DOSING_INTERVAL = 12
NUM_DAYS = 5
SIM_STEP = 0.1

HALF_LIFE = 6.0
V_D = 56.0
KA = 0.8
BIOAVAILABILITY = 0.40
MW = 171.24

KI_NM = 140.0
FREE_FRACTION = 1.00

THERAPEUTIC_MIN = 2000.0
THERAPEUTIC_MAX = 15000.0

time_steps = np.arange(0, NUM_DAYS * 24, SIM_STEP)
num_points = len(time_steps)

ke = np.log(2) / HALF_LIFE

amt_gut = np.zeros(num_points)
amt_plasma = np.zeros(num_points)

current_gut = 0.0
current_plasma = 0.0

steps_per_dose = int(DOSING_INTERVAL / SIM_STEP)

for i, t in enumerate(time_steps):
    if i % steps_per_dose == 0 and t < (NUM_DAYS * 24 - 1):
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

steady_state_peak = np.max(conc_plasma_ng_ml[-steps_per_dose:])
steady_state_trough = np.min(conc_plasma_ng_ml[-steps_per_dose:])
avg_occupancy_ss = np.mean(receptor_occupancy[-steps_per_dose:])
time_in_window = np.sum((conc_plasma_ng_ml >= THERAPEUTIC_MIN) & (conc_plasma_ng_ml <= THERAPEUTIC_MAX)) * SIM_STEP

fig, axs = plt.subplots(3, 1, figsize=(10, 12), sharex=True)

axs[0].plot(time_steps, conc_plasma_ng_ml, color='blue', label='Total Plasma Conc.')
axs[0].axhspan(THERAPEUTIC_MIN, THERAPEUTIC_MAX, color='green', alpha=0.15, label='Therapeutic Window')
axs[0].axhline(THERAPEUTIC_MIN, color='green', linestyle='--', alpha=0.7)
axs[0].axhline(THERAPEUTIC_MAX, color='red', linestyle='--', alpha=0.7)

for hour in range(0, NUM_DAYS * 24, DOSING_INTERVAL):
    if hour == 0:
        axs[0].axvline(hour, color='darkgreen', linestyle=':', alpha=0.5, label='Dose Ingestion')
    else:
        axs[0].axvline(hour, color='darkgreen', linestyle=':', alpha=0.5)

axs[0].set_ylabel('Plasma Concentration (ng/mL)')
axs[0].set_title('Gabapentin 600mg BID Pharmacokinetic Profile')
axs[0].legend(loc='upper right')
axs[0].grid(True, alpha=0.3)

axs[1].plot(time_steps, conc_plasma_nm, color='purple', label='Total Concentration (nM)')
axs[1].plot(time_steps, conc_free_nm, color='teal', label='Free Concentration (nM)')
axs[1].set_ylabel('Concentration (nM)')
axs[1].set_title('Molar Concentrations Profile')
axs[1].legend(loc='upper right')
axs[1].grid(True, alpha=0.3)

axs[2].plot(time_steps, receptor_occupancy, color='red', label='alpha2-delta Target Occupancy (%)')
axs[2].set_xlabel('Time (Hours)')
axs[2].set_ylabel('Subunit Binding (%)')
axs[2].set_title('VGCC alpha2-delta Subunit Occupancy Profile')
axs[2].legend(loc='lower right')
axs[2].grid(True, alpha=0.3)

plt.tight_layout()

simulation_summary = {
    "drug": "Gabapentin",
    "regimen": f"{DOSE_MG}mg every {DOSING_INTERVAL} hours for {NUM_DAYS} days",
    "modeled_bioavailability_pct": BIOAVAILABILITY * 100,
    "half_life_hours": HALF_LIFE,
    "estimated_free_fraction": FREE_FRACTION,
    "steady_state_peak_ng_ml": round(steady_state_peak, 2),
    "steady_state_trough_ng_ml": round(steady_state_trough, 2),
    "average_steady_state_occupancy_pct": round(avg_occupancy_ss, 2),
    "hours_spent_within_therapeutic_window": round(time_in_window, 1)
}

prompt = f"""
Analyze this Gabapentin simulation dataset at an escalated dose:
{json.dumps(simulation_summary, indent=2)}
Evaluate how the active LAT1 transport system's saturation lowers bioavailability down to 40%, flattening out peak plasma exposures relative to the doubled dose.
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
    print(f"\nAPI Error: {e}")

plt.show()
