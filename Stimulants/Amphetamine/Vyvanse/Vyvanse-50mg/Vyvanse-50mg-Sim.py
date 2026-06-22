import numpy as np
import matplotlib.pyplot as plt
import os
import json
from openai import OpenAI

DOSE_MG = 50.0       
DOSING_INTERVAL = 24 
NUM_DAYS = 14        
SIM_STEP = 0.1       

KA_PRODRUG = 1.5     
K_CONV = 0.4         
MOLAR_CONVERSION = 0.297 

HALF_LIFE = 11.0     
V_D = 250.0          
MW = 135.21          

KI_NM = 60.0         
FREE_FRACTION = 0.80 

THERAPEUTIC_MIN = 10.0
THERAPEUTIC_MAX = 50.0

time_steps = np.arange(0, NUM_DAYS * 24, SIM_STEP)
num_points = len(time_steps)

ke = np.log(2) / HALF_LIFE

amt_prodrug_gut = np.zeros(num_points)
amt_prodrug_plasma = np.zeros(num_points)
amt_active_plasma = np.zeros(num_points)

current_prodrug_gut = 0.0
current_prodrug_plasma = 0.0
current_active_plasma = 0.0

steps_per_day = int(24 / SIM_STEP)

for i, t in enumerate(time_steps):
    step_in_day = i % steps_per_day
    
    if step_in_day == 0 and t < (NUM_DAYS * 24 - 1):
        current_prodrug_gut += DOSE_MG * 1000

    d_pd_gut = -KA_PRODRUG * current_prodrug_gut * SIM_STEP
    d_pd_plasma = (KA_PRODRUG * current_prodrug_gut - K_CONV * current_prodrug_plasma) * SIM_STEP
    d_act_plasma = (K_CONV * current_prodrug_plasma * MOLAR_CONVERSION - ke * current_active_plasma) * SIM_STEP
    
    current_prodrug_gut += d_pd_gut
    current_prodrug_plasma += d_pd_plasma
    current_active_plasma += d_act_plasma
    
    amt_prodrug_gut[i] = current_prodrug_gut
    amt_prodrug_plasma[i] = current_prodrug_plasma
    amt_active_plasma[i] = current_active_plasma

conc_plasma_ng_ml = amt_active_plasma / V_D

conc_plasma_nm = (conc_plasma_ng_ml / MW) * 1000
conc_free_nm = conc_plasma_nm * FREE_FRACTION

receptor_occupancy = (conc_free_nm / (conc_free_nm + KI_NM)) * 100

steady_state_peak = np.max(conc_plasma_ng_ml[-int(24/SIM_STEP):])
steady_state_trough = np.min(conc_plasma_ng_ml[-int(24/SIM_STEP):])
avg_occupancy_ss = np.mean(receptor_occupancy[-int(24/SIM_STEP):])
time_in_window = np.sum((conc_plasma_ng_ml >= THERAPEUTIC_MIN) & (conc_plasma_ng_ml <= THERAPEUTIC_MAX)) * SIM_STEP

fig, axs = plt.subplots(3, 1, figsize=(10, 12), sharex=True)

axs[0].plot(time_steps, conc_plasma_ng_ml, color='blue', label='Active d-Amphetamine Conc.')
axs[0].axhspan(THERAPEUTIC_MIN, THERAPEUTIC_MAX, color='green', alpha=0.15, label='Therapeutic Window')
axs[0].axhline(THERAPEUTIC_MIN, color='green', linestyle='--', alpha=0.7)
axs[0].axhline(THERAPEUTIC_MAX, color='red', linestyle='--', alpha=0.7)

for day in range(2):
    axs[0].axvline(day * 24, color='darkgreen', linestyle=':', alpha=0.7, label='Prodrug Ingestion' if day == 0 else "")

axs[0].set_ylabel('Active Concentration (ng/mL)')
axs[0].set_title('Vyvanse 50mg QAM Prodrug Simulation Profile')
axs[0].legend(loc='upper left')
axs[0].grid(True, alpha=0.3)

axs[1].plot(time_steps, conc_plasma_nm, color='purple', label='Total Concentration (nM)')
axs[1].plot(time_steps, conc_free_nm, color='teal', label='Free Concentration (nM)')
axs[1].set_ylabel('Concentration (nM)')
axs[1].set_title('Molar Active Concentrations Profile')
axs[1].legend(loc='upper left')
axs[1].grid(True, alpha=0.3)

axs[2].plot(time_steps, receptor_occupancy, color='red', label='DAT Occupancy (%)')
axs[2].axhline(50, color='black', linestyle=':')
axs[2].set_xlabel('Time (Hours)')
axs[2].set_ylabel('Receptor Occupancy (%)')
axs[2].set_title('Dopamine Transporter (DAT) Blockade Profile')
axs[2].legend(loc='lower right')
axs[2].grid(True, alpha=0.3)

plt.tight_layout()

simulation_summary = {
    "drug": "Vyvanse (Lisdexamfetamine Dimesylate)",
    "regimen": f"{DOSE_MG}mg once daily for {NUM_DAYS} days",
    "cleavage_rate_k_conv": K_CONV,
    "active_half_life_hours": HALF_LIFE,
    "daily_peak_active_ng_ml": round(steady_state_peak, 2),
    "overnight_trough_active_ng_ml": round(steady_state_trough, 2),
    "average_active_occupancy_pct": round(avg_occupancy_ss, 2),
    "hours_spent_within_therapeutic_window": round(time_in_window, 1),
    "total_simulation_hours": NUM_DAYS * 24
}

prompt = f"""
Analyze this Vyvanse dataset:
{json.dumps(simulation_summary, indent=2)}
Evaluate the enzymatic rate-limiting profile and active metabolite levels over time.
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
    print(f"\nAPI Error. Details: {e}")

plt.show()
