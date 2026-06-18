import numpy as np
import matplotlib.pyplot as plt
import os
import json
from openai import OpenAI

DOSE_MG = 20.0       
DOSING_INTERVAL = 24 
SECOND_DOSE_DELAY = 4.0 
NUM_DAYS = 14        
SIM_STEP = 0.1       

HALF_LIFE = 2.5      
V_D = 180.0          
KA = 1.00            
BIOAVAILABILITY = 0.30
MW = 233.31          

KI_NM = 100.0         
FREE_FRACTION = 0.85 

THERAPEUTIC_MIN = 5.0
THERAPEUTIC_MAX = 25.0

time_steps = np.arange(0, NUM_DAYS * 24, SIM_STEP)
num_points = len(time_steps)

ke = np.log(2) / HALF_LIFE

amt_gut = np.zeros(num_points)
amt_plasma = np.zeros(num_points) 

current_gut = 0.0
current_plasma = 0.0

# Calculate exact integer steps for robust timing
steps_per_day = int(24 / SIM_STEP)
d2_step_delay = int(SECOND_DOSE_DELAY / SIM_STEP)

for i, t in enumerate(time_steps):
    step_in_day = i % steps_per_day
    
    # Dose 1 (Morning) - Triggers exactly at step 0 of the day
    if step_in_day == 0 and t < (NUM_DAYS * 24 - 1):
        current_gut += DOSE_MG * BIOAVAILABILITY * 1000 

    # Dose 2 (Afternoon) - Triggers exactly 4 hours (40 steps) later
    if step_in_day == d2_step_delay and t < (NUM_DAYS * 24 - 1):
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

# Mark out the dosing indicators cleanly on the first 2 days
for day in range(2):
    axs[0].axvline(day * 24, color='darkgreen', linestyle=':', alpha=0.7, label='Dose 1 (Morning)' if day == 0 else "")
    axs[0].axvline(day * 24 + SECOND_DOSE_DELAY, color='orange', linestyle=':', alpha=0.7, label='Dose 2 (Afternoon)' if day == 0 else "")

axs[0].set_ylabel('Plasma Concentration (ng/mL)')
axs[0].set_title('Ritalin IR Pharmacokinetic Profile & Dosing Marks (Fixed)')
axs[0].legend(loc='upper left')
axs[0].grid(True, alpha=0.3)

axs[1].plot(time_steps, conc_plasma_nm, color='purple', label='Total Concentration (nM)')
axs[1].plot(time_steps, conc_free_nm, color='teal', label='Free Concentration (nM) [DAT Sites]')
axs[1].set_ylabel('Concentration (nM)')
axs[1].set_title('Molar Concentrations: High Free Fraction Profile')
axs[1].legend(loc='upper left')
axs[1].grid(True, alpha=0.3)

axs[2].plot(time_steps, receptor_occupancy, color='red', label='DAT Occupancy (%)')
axs[2].axhline(50, color='black', linestyle=':', label='Clinical Cognitive Optimization Threshold (~50-70%)')
axs[2].set_xlabel('Time (Hours)')
axs[2].set_ylabel('Receptor Occupancy (%)')
axs[2].set_title('Dopamine Transporter (DAT) Blockade Profile')
axs[2].legend(loc='lower right')
axs[2].grid(True, alpha=0.3)

plt.tight_layout()

simulation_summary = {
    "drug": "Ritalin IR (Methylphenidate)",
    "regimen": f"{DOSE_MG}mg twice daily (4h apart) for {NUM_DAYS} days",
    "half_life_hours": HALF_LIFE,
    "binding_affinity_ki_nm": KI_NM,
    "plasma_protein_binding_pct": (1 - FREE_FRACTION) * 100,
    "daily_peak_ng_ml": round(steady_state_peak, 2),
    "overnight_trough_ng_ml": round(steady_state_trough, 2),
    "average_active_occupancy_pct": round(avg_occupancy_ss, 2),
    "hours_spent_within_therapeutic_window": round(time_in_window, 1),
    "total_simulation_hours": NUM_DAYS * 24
}

prompt = f"""
You are an expert clinical pharmacologist specializing in ADHD treatments. Analyze this Ritalin IR dataset:

{json.dumps(simulation_summary, indent=2)}

Please provide a concise clinical evaluation:
1. Explain how a 2.5-hour half-life changes steady-state rules. Why is there zero drug accumulation from Day 1 to Day 14?
2. Discuss the visual "double-peak" impact of taking two immediate-release doses 4 hours apart. 
3. Address the overnight drop-off. Why is a near-zero trough essential for preventing stimulant-induced insomnia?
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
