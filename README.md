# NeuroMed-Sim-Library

[Project overview](https://vxxqv.github.io/#neuromed-sim-library)

**NeuroMed-Sim-Library** is a Python-based computational simulation library for modelling neurological medication behaviour through pharmacokinetic-style simulations, generated Matplotlib graphs, and optional AI-written explanations.

The project is organised by medication class, then by compound or formulation, then by the specific simulation case. Each simulation is designed to turn pharmacological parameters such as half-life, bioavailability, absorption rate, molecular weight, free fraction, and binding affinity into a visual time-based model.

This repository is not intended to be medical advice, a treatment guide, or a dosing tool. It is an educational computational biology and neuroscience project focused on simulation, graphing, and model interpretation.

## Offline quickstart

Generate a PNG of a fictional marker decaying in one compartment. The fraction remaining halves every four arbitrary ticks. The example uses fixed inputs and runs without a display, an API key, or a connection after installing its dependencies.

Extract the v0.1.0 source ZIP and run the commands from its root. The release includes a preview PNG and `SHA256SUMS.txt` for checking downloaded files. The tested setup uses CPython 3.14 on x86-64 Linux and Windows with [requirements-example.txt](requirements-example.txt). [NeuroMed-Sim-Library v0.1.0](https://github.com/vxxqv/NeuroMed-Sim-Library/releases/tag/v0.1.0)

### Linux

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements-example.txt
.venv/bin/python examples/marker_decay.py --output marker-decay.png
```

### Windows PowerShell

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements-example.txt
.\.venv\Scripts\python.exe examples/marker_decay.py --output marker-decay.png
```

Open `marker-decay.png` to view the fictional curve. The output is an 864 × 528 PNG. Choose a fresh filename to keep any earlier render.

### Verify the fictional example

Use the same virtual environment to check installed dependencies, numerical checkpoints, and headless PNG output.

```sh
.venv/bin/python -m pip check
.venv/bin/python -B -m unittest discover -s tests -k fictional
.venv/bin/python -B -m unittest discover -s tests -k without_a_display
```

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -k fictional
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -k without_a_display
```

The release checks passed on Ubuntu and Windows. [Recorded release checks](https://github.com/vxxqv/NeuroMed-Sim-Library/actions/runs/46306817699)

---

## Repository Structure

The repository is organised by medication class first. Inside each class, the files are split by drug or formulation, and then by the individual simulation case.

```text
NeuroMed-Sim-Library/
│
├── Benzodiazepines/
│   ├── Alprazolam/
│   │   ├── Alprazolam-0.25mg/
│   │   │   ├── Alprazolam-0.25mg-Graph.png
│   │   │   └── Alprazolam-0.25mg-Sim.py
│   │   │
│   │   └── Alprazolam-0.5mg/
│   │
│   └── Diazepam/
│       ├── Diazepam-2mg/
│       └── Diazepam-5mg/
│
├── Gabapentinoids/
│   ├── Gabapentin/
│   │   ├── Gabapentin-300mg/
│   │   └── Gabapentin-600mg/
│   │
│   └── Pregabalin/
│       ├── Pregabalin-75mg/
│       └── Pregabalin-150mg/
│
├── NMDAs/
│   ├── Ketamine (Oral - For Depression)/
│   │   ├── Ketamine-100mg/
│   │   │   ├── Ketamine-100mg-Graph.png
│   │   │   └── Ketamine-100mg-Sim.py
│   │   │
│   │   └── Ketamine-200mg/
│   │
│   └── Memantine/
│       ├── Memantine-5mg/
│       └── Memantine-10mg/
│
├── SNRIs/
│   ├── Duloxetine/
│   │   ├── Duloxetine-30mg/
│   │   └── Duloxetine-60mg/
│   │
│   └── Venlafaxine/
│       ├── Venlafaxine-75mg/
│       └── Venlafaxine-150mg/
│
├── SSRIs/
│   ├── Escitalopram/
│   │   ├── Escitalopram-10mg/
│   │   │   ├── Escitalopram-10mg-Graph.png
│   │   │   └── Escitalopram-10mg-Sim.py
│   │   │
│   │   └── Escitalopram-20mg/
│   │
│   ├── Fluoxetine/
│   │   ├── Fluoxetine-20mg/
│   │   └── Fluoxetine40mg/
│   │
│   └── Sertraline/
│       ├── Sertraline-50mg/
│       └── Sertraline-100mg/
│
├── Stimulants/
│   ├── Amphetamine/
│   │   ├── Adderall-IR/
│   │   │   ├── Adderall-IR-20mg/
│   │   │   │   └── Adderall-IR-20mg-Sim.py
│   │   │   │
│   │   │   └── Adderall-IR-30mg/
│   │   │
│   │   ├── Adderall-XR/
│   │   │   ├── Adderall-XR-20mg/
│   │   │   └── Adderall-XR-30mg/
│   │   │
│   │   └── Vyvanse/
│   │       ├── Vyvanse-50mg/
│   │       └── Vyvanse-70mg/
│   │
│   ├── Desoxyn/
│   │   ├── Desoxyn-20mg/
│   │   └── Desoxyn-30mg/
│   │
│   └── Methylphenidate/
│       ├── Concerta/
│       │   ├── Concerta-54mg/
│       │   └── Concerta-72mg/
│       │
│       └── Ritalin-IR/
│           ├── Ritalin-IR-20mg/
│           └── Ritalin-IR-30mg/
│
├── LICENSE
└── prerequisites
```

Most simulation folders follow this general file pathway:

```text
Medication-Class/
└── Drug-or-Formulation/
    └── Simulation-Case/
        ├── Simulation-Case-Graph.png
        └── Simulation-Case-Sim.py
```

Some folders currently contain both a generated graph and a Python simulation file, while others currently contain only the simulation script. This is expected because the repository is still being expanded.

---

## Example File Pathways

A standard SSRI simulation pathway looks like this:

```text
SSRIs/
└── Escitalopram/
    └── Escitalopram-10mg/
        ├── Escitalopram-10mg-Graph.png
        └── Escitalopram-10mg-Sim.py
```

A stimulant simulation pathway looks like this:

```text
Stimulants/
└── Amphetamine/
    └── Adderall-IR/
        └── Adderall-IR-20mg/
            └── Adderall-IR-20mg-Sim.py
```

An NMDA-related simulation pathway looks like this:

```text
NMDAs/
└── Ketamine (Oral - For Depression)/
    └── Ketamine-100mg/
        ├── Ketamine-100mg-Graph.png
        └── Ketamine-100mg-Sim.py
```

---

## What the Simulations Model

Each simulation uses a simplified computational model to estimate how a selected compound behaves over time. The scripts usually define constants such as:

```python
DOSE_MG
DOSING_INTERVAL
NUM_DAYS
SIM_STEP
HALF_LIFE
V_D
KA
BIOAVAILABILITY
MW
KI_NM
FREE_FRACTION
THERAPEUTIC_MIN
THERAPEUTIC_MAX
```

The model then uses these values to simulate concentration over time. The scripts generally calculate:

* plasma concentration
* estimated free concentration
* molar concentration
* approximate target occupancy
* peak and trough values
* time spent within a selected model reference range
* a structured simulation summary

The purpose is to make the pharmacokinetic behaviour easier to visualise and interpret computationally.

---

## Graph Output

The Matplotlib output is usually organised into multiple panels. A typical graph includes:

1. **Plasma concentration over time**
   This shows how the simulated concentration changes across the selected time period.

2. **Free and molar concentration**
   This converts the modelled plasma concentration into additional units for comparison.

3. **Approximate target occupancy**
   This estimates target occupancy using a simplified binding-style calculation.

The graph output is one of the main parts of the project because it turns raw numerical simulation into something easier to understand visually.

---

## AI Explanation Feature

To use the AI explanation feature, set an environment variable called:

```bash
OPENAI_API_KEY
```

Example:

```bash
setx OPENAI_API_KEY "your_api_key_here"
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/vxxqv/NeuroMed-Sim-Library.git
cd NeuroMed-Sim-Library
```

Install the required Python libraries:

```bash
pip install numpy matplotlib openai
```

The project currently depends on:

```text
numpy
matplotlib
openai
```

---


## Current Features

* Python-based neurological medication simulations
* Medication classes separated into clear folders
* Individual simulation cases for different compounds/formulations
* Matplotlib concentration-time graphs
* Free concentration and molar concentration calculations
* Approximate target occupancy modelling
* JSON-style simulation summaries
* Optional OpenAI-generated explanation
* Simple folder structure that can be expanded with more simulations


## Educational Use

This repository is mainly useful for learning and experimentation in:

* computational biology
* neuroscience
* neuropharmacology
* pharmacokinetic modelling
* scientific Python
* Matplotlib graphing
* AI-assisted scientific explanation

The project is designed to show how biological and pharmacological concepts can be represented through code.

---

## Disclaimer

This repository is for educational and computational simulation purposes only. It is not medical advice, not a prescription tool, not a dosing guide, and not a substitute for professional medical judgement.

Medication names and dose labels in this repository are used only as simulation case names. The outputs should not be used to make decisions about real medication use.

If you are currently thinking about or are taking one of these medications please get proper clinical guidance and do not refer to this simulation for personal medical assistance.

---

## License

This project is licensed under the **MIT License**.

See the [security policy](SECURITY.md) for private reporting instructions.

---

## Author

Created by **vxxqv**.

This project is part of a broader interest in computational biology, neuroscience, pharmacology and bioinformatics.
