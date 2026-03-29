# Step-by-Step Guide to Generate CRSS Analysis Figure

This package contains the codes and data required to generate the Critical Resolved Shear Stress (CRSS) analysis plots, specifically the 4-panel figure `CRSS_analysis_with_force2.png`.

## Workflow Steps

### Step 1: Environment Setup
Ensure you have a Python 3 environment with the necessary scientific libraries. If you are using the existing workspace environment, activate it:
```bash
source /scratch16/jelawad1/jing/.venv/bin/activate
```
If you need to install dependencies manually:
```bash
pip install pandas numpy matplotlib
```

### Step 2: Navigate to the Package Directory
Change your current working directory to the package folder where the script and data are located:
```bash
cd /home/jluo32/scr16_jelawad1/jing/Jing_Luo/ParadisJHU06012020/paradis/FR_Analysis_Package
```

### Step 3: Verify Data Structure
Ensure the following directories and files are present in the folder:
- `read_CRSS.py` (Main script)
- `first_pass_summary.txt`, `first_pass_summary_wtH.txt`, `first_pass_summary_linear.txt` (Summary tables)
- Subfolders like `200_2_1_FRsource/` (Containing `max_stress_log.txt`)
- `800_2_5_FRsource/OUTPUT228_Force/` (Containing force data)

### Step 4: Run the Analysis Script
Execute the Python script to process the data and generate the plots:
```bash
python read_CRSS.py
```

### Step 5: Review Output
Upon successful execution, the script will generate a high-resolution image file:
- **File**: `CRSS_analysis_with_force2.png`
- **Contents**: 
    - **(a)** CRSS vs. Dislocation Source Length $L$.
    - **(b)** CRSS vs. Core Radius $r_c$ (comparing H-free, H-charged, and Linear models).
    - **(c)** CRSS vs. Hydrogen Concentration $\chi_0$.
    - **(d)** Hydrogen-induced force vs. Dislocation curvature.

---
## Troubleshooting
- **Missing Data**: If the script prints "File not found", ensure the subfolders were copied correctly with their `max_stress_log.txt` files intact.
- **Font Warning**: "Nimbus Roman" is preferred for publication quality. If it is missing, the script will fallback to the system's default serif font automatically.

## Step 0: Virtual Environment Setup (Optional but Recommended)
To reproduce the exact environment, you can create a new virtual environment and install the dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
