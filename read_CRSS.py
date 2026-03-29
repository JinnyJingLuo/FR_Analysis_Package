#！/usr/bin/env anaconda3 python
import pandas as pd
from io import StringIO
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec 
import matplotlib.font_manager as fm
from pathlib import Path
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec 
import matplotlib.font_manager as fm
import matplotlib.patches as patches

def plot_max_stress(ax1, ax3):
    length = {"200", "400", "800"}
    r0 = {"2", "4", "8"}
    chi0 = {"1", "2", "5"}

    # Create a list to store all data
    max_stress_data = []

    for l in length:
        for r in r0:
            for c in chi0:
                filepath = f'./{l}_{r}_{c}_FRsource/max_stress_log.txt'
                if os.path.exists(filepath):
                    max_stress, idx, p1, p2 = read_max_stress_log(filepath)
                    max_stress_data.append({
                        'length': l,
                        'r0': r,
                        'chi0': c,
                        'max_stress': max_stress,
                        'index': idx,
                        'param1': p1,
                        'param2': p2,
                        'folder': f'{l}_{r}_{c}_FRsource'
                    })
                    print(f"✅ {l}_{r}_{c}_FRsource: {max_stress:.2e}")
                else:
                    print(f"❌ File not found: {filepath}")

    # Convert to DataFrame
    df = pd.DataFrame(max_stress_data)
    print(f"\n📊 Collected data from {len(df)} folders:")
    print(df.iloc[0])

    # Enhanced style settings for publication quality
    # Fix: Use correct style name or set manually
    try:
        plt.style.use('seaborn-v0_8-whitegrid')
    except:
        # Use alternative style if seaborn not available
        plt.style.use('default')
        plt.rcParams['axes.grid'] = True
        plt.rcParams['grid.alpha'] = 0.3
        plt.rcParams['axes.axisbelow'] = True

    # Font settings with fallback
    try:
        plt.rcParams['font.family'] = 'Nimbus Roman'
    except:
        plt.rcParams["font.family"] = "serif"
    plt.rcParams.update({
        'font.size': 14,
        'axes.labelsize': 16,
        'axes.titlesize': 18,
        'legend.fontsize': 14,
        'xtick.labelsize': 14,
        'ytick.labelsize': 14,
        'axes.linewidth': 1.5,
        'grid.linewidth': 0.8,
        'lines.linewidth': 2.5,
        'lines.markersize': 8,
        'figure.dpi': 300,
        'savefig.dpi': 300,
        'savefig.bbox': 'tight',
        'axes.spines.top': False,
        'axes.spines.right': False,
        'grid.alpha': 0.3
    })

    # Color palette for consistency
    colors = ['red', 'black', 'blue']

    l400_data = df[df['length'] == '400']
    for i, chi in enumerate(sorted(chi0, key=int)):
        subset = l400_data[l400_data['chi0'] == chi]
        r0_vals = subset['r0'].values
        stresses = subset['max_stress'].values
        
        # Sort by r0
        sorted_data = sorted(zip(r0_vals, stresses), key=lambda x: int(x[0]))
        r0_vals, stresses = zip(*sorted_data)
        r0_vals = [int(x) for x in r0_vals]
        stresses = [x/1e6 for x in stresses]
        
        ax1.plot(r0_vals, stresses, 'o-', color=colors[i], 
                label=rf'$\chi_0$ = 0.0{chi}', linewidth=2.5, markersize=8,
                markerfacecolor='white', markeredgewidth=2, markeredgecolor=colors[i])

    ax1.set_xlabel(r'$r_c$ $(b)$')
    ax1.set_ylabel('H-induced Stress (MPa)')
    # ax1.set_title('L = 400b',  pad=20)
    ax1.legend(frameon=True, fancybox=True, loc='best')
    ax1.grid(True, alpha=0.3, linestyle='--')
    ax1.set_xlim(1.5, 8.5)


    r2_data = df[df['r0'] == '2']
    for i, lens in enumerate(sorted(length, key=int)):
        subset = r2_data[r2_data['length'] == lens]
        chi0_vals = subset['chi0'].values
        stresses = subset['max_stress'].values
        
        # Sort by chi0
        sorted_data = sorted(zip(chi0_vals, stresses), key=lambda x: int(x[0]))
        chi0_vals, stresses = zip(*sorted_data)
        chi0_vals = [int(x) for x in chi0_vals]
        stresses = [x/1e6 for x in stresses]
        
        ax3.plot(chi0_vals, stresses, 'X',
            color=colors[i], markersize=10, markerfacecolor=colors[i],
            markeredgewidth=2, markeredgecolor='black',
            label=f"Max H Stress" )
                # label=f'L = {lens}b', linewidth=2.5, markersize=8,
                # markerfacecolor='white', markeredgewidth=2, markeredgecolor=colors[i])

    ax3.set_xlabel(r'$\chi_0(\times 10^{-2})$'  )
    ax3.set_ylabel('H-induced Stress (MPa)'  )
    # ax3.set_title(r'$r_c$ = 2b'  , pad=20)
    ax3.legend(frameon=True, fancybox=True, shadow=True, loc='best')
    ax3.grid(True, alpha=0.3, linestyle='--')
    ax3.set_xlim(0.5, 5.5)

    # Add subplot labels (a), (b), (c)
    for i, ax in enumerate([ax1, ax3]):
        ax.text(-0.1, 1.05, f'({chr(97+i)})', transform=ax.transAxes, 
                fontsize=18  , va='bottom', ha='right')
        
        # Improve tick formatting
        ax.tick_params(axis='both', which='major', length=6, width=1.5)
        ax.tick_params(axis='both', which='minor', length=3, width=1)
        
        # Format y-axis to show values in scientific notation if needed
        ax.ticklabel_format(style='plain', axis='y')


def read_max_stress_log(filename):
    with open(filename, 'r') as file:
        line = file.readline().strip()
        values = line.split()
        
        max_stress = float(values[0])
        index_1 = int(values[1])
        param_1 = int(values[2])
        param_2 = int(values[3])
        
        return max_stress, index_1, param_1, param_2

def matlab_like_interp1(x, y, xq):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    xq = float(xq)
    order = np.argsort(x)
    x_sorted = x[order]
    y_sorted = y[order]
    if xq < x_sorted[0] or xq > x_sorted[-1]:
        return np.nan
    if np.allclose(x_sorted[0], x_sorted[-1]):
        return np.nan
    return np.interp(xq, x_sorted, y_sorted)

def curvature_from_midpoint_deflection(d, L=800.0):
    d = np.asarray(d, dtype=float)
    return 2.0*d / (d**2 + (L/2.0)**2)

def convert_series(n_files=100, folder=".", prefix="Exstress"):
    repulsive_force = np.full(n_files, np.nan, dtype=float)
    distance = np.full(n_files, np.nan, dtype=float)
    folder = Path(folder)

    for t in range(1, n_files + 1):
        filename = folder / f"{prefix}{t+1}.txt"
        if not filename.exists():
            print("No file:", filename)
            continue
        Result = np.loadtxt(filename, dtype=float)
        if Result.ndim == 1:
            Result = Result[None, :]

        applied_stress_b = Result[:, 0:3]
        total_stress_b   = Result[:, 3:6]
        start_point      = Result[:, 6:9]
        end_point        = Result[:, 9:12]
        xi_direction     = Result[:, 12:15]
        b_direction      = Result[:, 15:18]
        mid_point = 0.5 * (start_point + end_point)

        xi_norm = np.linalg.norm(xi_direction, axis=1, keepdims=True)
        xi_norm_safe = np.where(xi_norm == 0.0, 1.0, xi_norm)
        xi_unit = xi_direction / xi_norm_safe

        delta_stress = total_stress_b - applied_stress_b
        force = np.cross(delta_stress, xi_unit)
        force_on_b = np.einsum('ij,ij->i', force, b_direction)

        lmp = (mid_point[:, 0] - 2.0*mid_point[:, 1] + mid_point[:, 2]) / np.sqrt(6.0)
        lmp_y = (mid_point[:, 0] - mid_point[:, 2]) * (np.sqrt(2.0)/2.0)

        repulsive_force[t-1] = matlab_like_interp1(lmp, force_on_b, 0.0)
        distance[t-1]        = matlab_like_interp1(lmp, lmp_y, 0.0)

    return repulsive_force, distance


if __name__ == "__main__":
    length = {"200", "400", "800"}
    r0 = {"2", "4", "8"}
    chi0 = {"1", "2", "5"}

    # Create a list to store all data
    max_stress_data = []

    for l in length:
        for r in r0:
            for c in chi0:
                filepath = f'./{l}_{r}_{c}_FRsource/max_stress_log.txt'
                if os.path.exists(filepath):
                    max_stress, idx, p1, p2 = read_max_stress_log(filepath)
                    max_stress_data.append({
                        'length': l,
                        'r0': r,
                        'chi0': c,
                        'max_stress': max_stress/1e6,
                        'index': idx,
                        'param1': p1,
                        'param2': p2,
                        'folder': f'{l}_{r}_{c}_FRsource'
                    })
                    print(f"✅ {l}_{r}_{c}_FRsource: {max_stress:.2e}")
                else:
                    print(f"❌ File not found: {filepath}")

    # Convert to DataFrame
    df_max = pd.DataFrame(max_stress_data)
    print(f"\n📊 Collected data from {len(df_max)} folders:")
    print(df_max.iloc[0])


    length = {"200", "400", "800"}
    r0 = {"2", "4", "8"}
    chi0 = {"1", "2", "5"}

    df = pd.read_csv("first_pass_summary.txt", sep=r"\s+", header=None,
                    names=['length', 'r0', 'chi0', 'CRSS'])
    df_Hfree = pd.read_csv("first_pass_summary_wtH.txt", sep=r"\s+", header=None,
                    names=['length', 'r0', 'chi0', 'CRSS'])
    df_H_linear = pd.read_csv("first_pass_summary_linear.txt", sep=r"\s+", header=None,
                    names=['length', 'r0', 'chi0', 'CRSS'])
    print(df_Hfree)

    try:
        plt.style.use('seaborn-v0_8-whitegrid')
    except:
        # Use alternative style if seaborn not available
        plt.style.use('default')
        plt.rcParams['axes.grid'] = True
        plt.rcParams['grid.alpha'] = 0.3
        plt.rcParams['axes.axisbelow'] = True

    # Font settings with fallback
    try:
        plt.rcParams['font.family'] = 'Nimbus Roman'
    except:
        plt.rcParams["font.family"] = "serif"
    plt.rcParams.update({
        'font.size': 14,
        'axes.labelsize': 12,
        'axes.titlesize': 18,
        'legend.fontsize': 12,
        'xtick.labelsize': 12,
        'ytick.labelsize': 12,
        'axes.linewidth': 1.5,
        'grid.linewidth': 0.8,
        'lines.linewidth': 2.5,
        'lines.markersize': 8,
        'figure.dpi': 300,
        'savefig.dpi': 300,
        'savefig.bbox': 'tight',
        'axes.spines.top': False,
        'axes.spines.right': False,
        'grid.alpha': 0.3
    })

    # Color palette for consistency
    colors = ['red', 'black', 'blue']

    fig = plt.figure(figsize=(10, 8))
    gs = GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.3)

    # Plot 1: L=400, varying r0 for different chi0
    # ax1 = fig.add_subplot(gs[0, 0])
    ax3 = fig.add_subplot(gs[1, 0])
    # plot_max_stress(ax1, ax3)

    ax1 = fig.add_subplot(gs[0, 1])
    l400_data = df[df['length'] == 400]
    l400_max = df_max[df_max['length'] == '400']
    l400_Hfree = df_Hfree[df_Hfree['length'] == 400]
    l400_H_linear = df_H_linear[df_H_linear['length'] == 400]
    print(l400_max)
    for i, chi in enumerate(sorted(chi0, key=int)):
        subset = l400_data[l400_data['chi0'] == int(chi)]
        subset_Hfree = l400_Hfree[l400_Hfree['chi0'] == int(chi)]
        subset_H_linear = l400_H_linear[l400_H_linear['chi0'] == int(chi)]
        r0_vals = subset['r0'].values
        stresses = subset['CRSS'].values
        stresses_Hfree = subset_Hfree['CRSS'].values
        r0_vals_Hfree = subset_Hfree['r0'].values
        stresses_H_linear = subset_H_linear['CRSS'].values
        r0_vals_H_linear = subset_H_linear['r0'].values
        print(f"chi0={chi}, r0={r0_vals}, stresses={stresses}")
        print(f"chi0={chi}, r0_Hfree={r0_vals_Hfree}, stresses_Hfree={stresses_Hfree}")
        print(f"chi0={chi}, r0_H_linear={r0_vals_H_linear}, stresses_H_linear={stresses_H_linear}")
        # Sort by r0
        sorted_data = sorted(zip(r0_vals, stresses), key=lambda x: int(x[0]))
        sorted_data_Hfree = sorted(zip(r0_vals_Hfree, stresses_Hfree), key=lambda x: int(x[0]))
        sorted_data_H_linear = sorted(zip(r0_vals_H_linear, stresses_H_linear), key=lambda x: int(x[0]))
        r0_vals, stresses = zip(*sorted_data)
        r0_vals_Hfree, stresses_Hfree = zip(*sorted_data_Hfree)
        r0_vals_H_linear, stresses_H_linear = zip(*sorted_data_H_linear)
        r0_vals = [int(x) for x in r0_vals]
        r0_vals_Hfree = [int(x) for x in r0_vals_Hfree]
        r0_vals_H_linear = [int(x) for x in r0_vals_H_linear]
        stresses = [x/0.816 for x in stresses]
        stresses_Hfree = [x/0.816 for x in stresses_Hfree]
        stresses_H_linear = [x/0.816 for x in stresses_H_linear]
        if chi == '5':
            # 
            ax1.plot(r0_vals_Hfree, stresses_Hfree, 's-', color='gray',
                    label=rf'H-free', linewidth=3, markersize=12,
                    markerfacecolor='none', markeredgewidth=2, markeredgecolor='gray',
                    alpha=0.6, zorder=1)
    for i, chi in enumerate(sorted(chi0, key=int)):
        subset = l400_data[l400_data['chi0'] == int(chi)]
        subset_Hfree = l400_Hfree[l400_Hfree['chi0'] == int(chi)]
        subset_H_linear = l400_H_linear[l400_H_linear['chi0'] == int(chi)]
        r0_vals = subset['r0'].values
        stresses = subset['CRSS'].values
        stresses_Hfree = subset_Hfree['CRSS'].values
        r0_vals_Hfree = subset_Hfree['r0'].values
        stresses_H_linear = subset_H_linear['CRSS'].values
        r0_vals_H_linear = subset_H_linear['r0'].values
        print(f"chi0={chi}, r0={r0_vals}, stresses={stresses}")
        print(f"chi0={chi}, r0_Hfree={r0_vals_Hfree}, stresses_Hfree={stresses_Hfree}")
        print(f"chi0={chi}, r0_H_linear={r0_vals_H_linear}, stresses_H_linear={stresses_H_linear}")
        # Sort by r0
        sorted_data = sorted(zip(r0_vals, stresses), key=lambda x: int(x[0]))
        sorted_data_Hfree = sorted(zip(r0_vals_Hfree, stresses_Hfree), key=lambda x: int(x[0]))
        sorted_data_H_linear = sorted(zip(r0_vals_H_linear, stresses_H_linear), key=lambda x: int(x[0]))
        r0_vals, stresses = zip(*sorted_data)
        r0_vals_Hfree, stresses_Hfree = zip(*sorted_data_Hfree)
        r0_vals_H_linear, stresses_H_linear = zip(*sorted_data_H_linear)
        r0_vals = [int(x) for x in r0_vals]
        r0_vals_Hfree = [int(x) for x in r0_vals_Hfree]
        r0_vals_H_linear = [int(x) for x in r0_vals_H_linear]
        stresses = [x/0.816 for x in stresses]
        stresses_Hfree = [x/0.816 for x in stresses_Hfree]
        stresses_H_linear = [x/0.816 for x in stresses_H_linear]

        symbols = ['o', 's', '^']
        linestyles = ['-', '--', '-.']
        alphas = [0.9, 0.75, 0.6]  # 
        ax1.plot(r0_vals, stresses, marker=symbols[i], linestyle=linestyles[i], color=colors[i], 
                label=rf'$\chi_0$ = 0.0{chi}', linewidth=2.5, markersize=8,
                markerfacecolor='none', markeredgewidth=2, markeredgecolor=colors[i],
                alpha=alphas[i]) # 
                
    for i, chi in enumerate(sorted(chi0, key=int)):
        subset = l400_data[l400_data['chi0'] == int(chi)]
        subset_Hfree = l400_Hfree[l400_Hfree['chi0'] == int(chi)]
        subset_H_linear = l400_H_linear[l400_H_linear['chi0'] == int(chi)]
        r0_vals = subset['r0'].values
        stresses = subset['CRSS'].values
        stresses_Hfree = subset_Hfree['CRSS'].values
        r0_vals_Hfree = subset_Hfree['r0'].values
        stresses_H_linear = subset_H_linear['CRSS'].values
        r0_vals_H_linear = subset_H_linear['r0'].values
        print(f"chi0={chi}, r0={r0_vals}, stresses={stresses}")
        print(f"chi0={chi}, r0_Hfree={r0_vals_Hfree}, stresses_Hfree={stresses_Hfree}")
        print(f"chi0={chi}, r0_H_linear={r0_vals_H_linear}, stresses_H_linear={stresses_H_linear}")
        # Sort by r0
        sorted_data = sorted(zip(r0_vals, stresses), key=lambda x: int(x[0]))
        sorted_data_Hfree = sorted(zip(r0_vals_Hfree, stresses_Hfree), key=lambda x: int(x[0]))
        sorted_data_H_linear = sorted(zip(r0_vals_H_linear, stresses_H_linear), key=lambda x: int(x[0]))
        r0_vals, stresses = zip(*sorted_data)
        r0_vals_Hfree, stresses_Hfree = zip(*sorted_data_Hfree)
        r0_vals_H_linear, stresses_H_linear = zip(*sorted_data_H_linear)
        r0_vals = [int(x) for x in r0_vals]
        r0_vals_Hfree = [int(x) for x in r0_vals_Hfree]
        r0_vals_H_linear = [int(x) for x in r0_vals_H_linear]
        stresses = [x/0.816 for x in stresses]
        stresses_Hfree = [x/0.816 for x in stresses_Hfree]
        stresses_H_linear = [x/0.816 for x in stresses_H_linear]
        if chi == '1':
            ax1.plot(r0_vals_H_linear, stresses_H_linear, '*', color=colors[i],
                    label=rf'Linear ($\chi_0=0.0{chi}$)', linewidth=2.5, markersize=8,
                    markerfacecolor='white', markeredgewidth=2, markeredgecolor=colors[i])
        if chi == '2':
            ax1.plot(r0_vals_H_linear[1:], stresses_H_linear[1:], 'x', color=colors[i],
                    label=rf'Linear ($\chi_0=0.0{chi}$)', linewidth=2.5, markersize=8,
                    markerfacecolor='white', markeredgewidth=2, markeredgecolor=colors[i])
        # if chi == '5':
        #     ax1.plot(r0_vals_H_linear[-1], stresses_H_linear[-1], 'D', color=colors[i],
        #             label=rf'Linear ($\chi_0=0.0{chi}$)', linewidth=2.5, markersize=8,
        #             markerfacecolor='white', markeredgewidth=2, markeredgecolor=colors[i])

        # if chi == '2':
        #     ax1.plot(r0_vals_H_linear[1:], stresses_H_linear[1:], 'D', color=colors[i],
        #             label=rf'Linear model', linewidth=2.5, markersize=8,
        #             markerfacecolor='white', markeredgewidth=2, markeredgecolor=colors[i])

    ax1.set_xlabel(r'$r_c$ $(b)$')
    ax1.set_ylabel('CRSS (MPa)')
    # ax1.set_title('L = 400b',  pad=20)
    ax1.legend(frameon=True, fancybox=True, loc='upper right', ncol=1)
    ax1.grid(True, alpha=0.3, linestyle='--')
    ax1.set_xlim(1.5, 8.5)

    # Plot 2: chi0=2, varying length for different r0
    ax2 = fig.add_subplot(gs[0, 0])
    chi2_data = df[df['chi0'] == 5]
    print(chi2_data)
    max2_data = df_max[df_max['chi0'] == '5']
    print(max2_data)
    df_Hfree_2 = df_Hfree[df_Hfree['chi0'] == 5]
    df_Hlinear_2 = df_H_linear[df_H_linear['chi0'] == 5]

    for i, r in enumerate(sorted(r0, key=int)):
        subset_Hfree = df_Hfree_2[df_Hfree_2['r0'] == int(r)]
        lengths_Hfree = subset_Hfree['length'].values
        stresses_Hfree = subset_Hfree['CRSS'].values
        sorted_data_Hfree = sorted(zip(lengths_Hfree, stresses_Hfree), key=lambda x: int(x[0]))
        lengths_Hfree, stresses_Hfree = zip(*sorted_data_Hfree)
        lengths_Hfree = [int(x) for x in lengths_Hfree]
        stresses_Hfree = [x/0.816 for x in stresses_Hfree]
    
        symbols = ['o', 's', '^']
        ax2.plot(lengths_Hfree, stresses_Hfree, symbols[i]+'--', color=colors[i],
                label=rf'H-free ({r}b)', linewidth=2.5, markersize=8,
                markerfacecolor='white', markeredgewidth=2, markeredgecolor=colors[i])

    # for i, r in enumerate(sorted(r0, key=int)):
    #     if r == '2' or r == '4':
    #         continue  # Skip r0=2 to avoid duplicate legend entries
    #     subset_Hlinear = df_Hlinear_2[df_Hlinear_2['r0'] == int(r)]
    #     lengths_Hlinear = subset_Hlinear['length'].values
    #     stresses_Hlinear = subset_Hlinear['CRSS'].values
    #     sorted_data_Hlinear = sorted(zip(lengths_Hlinear, stresses_Hlinear), key=lambda x: int(x[0]))
    #     lengths_Hlinear, stresses_Hlinear = zip(*sorted_data_Hlinear)
    #     lengths_Hlinear = [int(x) for x in lengths_Hlinear]
    #     stresses_Hlinear = [x/0.816 for x in stresses_Hlinear]
    

    #     ax2.plot(lengths_Hlinear, stresses_Hlinear, 'D--', color=colors[i],
    #             label=rf'Linear ({r}b)', linewidth=2.5, markersize=8,
    #             markerfacecolor='white', markeredgewidth=2, markeredgecolor=colors[i])

    for i, r in enumerate(sorted(r0, key=int)):
        print(r)
        subset = chi2_data[chi2_data['r0'] == int(r)]
        lengths = subset['length'].values
        stresses = subset['CRSS'].values
        subset_Hfree = df_Hfree_2[df_Hfree_2['r0'] == int(r)]
        lengths_Hfree = subset_Hfree['length'].values
        stresses_Hfree = subset_Hfree['CRSS'].values
        lengths_Hlinear = df_Hlinear_2[df_Hlinear_2['r0'] == int(r)]['length'].values
        stresses_Hlinear = df_Hlinear_2[df_Hlinear_2['r0'] == int(r)]['CRSS'].values

        # Sort by length
        sorted_data = sorted(zip(lengths, stresses), key=lambda x: int(x[0]))
        sorted_data_Hlinear = sorted(zip(lengths_Hlinear, stresses_Hlinear), key=lambda x: int(x[0]))
        lengths, stresses = zip(*sorted_data)
        lengths_Hlinear, stresses_Hlinear = zip(*sorted_data_Hlinear)
        lengths = [int(x) for x in lengths]
        lengths_Hlinear = [int(x) for x in lengths_Hlinear]
        stresses = [x/0.816 for x in stresses]
        stresses_Hlinear = [x/0.816 for x in stresses_Hlinear]
        sorted_data_Hfree = sorted(zip(lengths_Hfree, stresses_Hfree), key=lambda x: int(x[0]))
        lengths_Hfree, stresses_Hfree = zip(*sorted_data_Hfree)
        lengths_Hfree = [int(x) for x in lengths_Hfree]
        stresses_Hfree = [x/0.816 for x in stresses_Hfree]

        symbols = ['o', 's', '^']
        ax2.plot(lengths, stresses, symbols[i]+'-', color=colors[i], 
                label=rf'$r_c$ = {r}b', linewidth=2.5, markersize=8,
                markerfacecolor=colors[i], markeredgewidth=2, markeredgecolor=colors[i])

    # for i, r in enumerate(sorted(r0, key=int)):
    #     for j, (_, row) in enumerate(max2_data[max2_data['r0'] == str(r)].iterrows()):
    #         ax2.plot(
    #             int(row['length']), row['max_stress'], 'X',
    #             color=colors[i], markersize=10, markerfacecolor=colors[i],
    #             markeredgewidth=2, markeredgecolor='black',
    #             label=(f"Max H Stress ({r}b)" if j == 0 else "_nolegend_")
    #         )

    ax2.set_xlabel(r'$L$ $(b)$',  )
    ax2.set_ylabel('CRSS (MPa)',  )
    ax2.grid(True, alpha=0.3, linestyle='--')
    ax2.set_xlim(150, 850)

    # =====
    sorted_r0 = sorted(r0, key=int)

    # 
    row_labels = [rf'$r_c = {r}b$' for r in sorted_r0]
    # 
    col_labels = [r'H-free', r'$\chi_0 = 0.05$']

    # 
    cell_text = [['', ''] for _ in sorted_r0]

    table = ax2.table(
        cellText=cell_text,
        rowLabels=row_labels,
        colLabels=col_labels,
        cellLoc='center',
        bbox=[0.56, 0.67, 0.4, 0.26],        # 
    )

    table.auto_set_font_size(False)
    table.set_fontsize(12)
    table.scale(0.5, 2)         # 

    # 
    for cell in table.get_celld().values():
        cell.set_linewidth(0)
        cell.set_facecolor('white')

    fig = ax2.get_figure()
    fig.canvas.draw()   # 

    # 
    bbox = table.get_window_extent(fig.canvas.get_renderer())

    # 
    inv = ax2.transAxes.inverted()
    (x0, y0) = inv.transform((bbox.x0, bbox.y0)) 
    (x1, y1) = inv.transform((bbox.x1, bbox.y1))
    width  = x1 - x0
    height = y1 - y0
    
    
    frame = patches.FancyBboxPatch(
        (x0, y0), width, height,
        boxstyle="square,pad=0.02",   #
        facecolor="white",
        edgecolor=(0, 0, 0, 0.2),   # 
        linewidth=0.8,
      
        mutation_aspect=1,
        transform=ax2.transAxes,
        zorder=table.get_zorder() -1
    )
    ax2.add_patch(frame)

    # ---- 阴影层 ----
    shadow = patches.FancyBboxPatch(
        (x0 + 0.01, y0 - 0.012), width, height,
        boxstyle="square,pad=0.02",
        facecolor="black",
        edgecolor="none",
        alpha=0.5,
        transform=ax2.transAxes,
        zorder=frame.get_zorder() - 1
    )
    ax2.add_patch(shadow)

    
    
    fig = ax2.get_figure()
    fig.canvas.draw()              #

    symbols = ['o', 's', '^']      
    nrows = len(sorted_r0)
    ncols = len(col_labels)

    
    for i in range(nrows):
        row_label_cell = table[i + 1, -1]
        row_label_cell.get_text().set_color(colors[i])

    
    for i in range(nrows):         
        color = colors[i]
        marker = symbols[i]
        for j in range(ncols):     
            if j == 0:
                dx = 0.07
            else:
                dx = 0.05

            cell = table[i + 1, j]


            x = cell.get_x() + cell.get_width() / 2
            y = cell.get_y() + cell.get_height() / 2


            if j == 0:   # H-free
                ls = '--'
                mfc = 'white'
            else:        # H-charged
                ls = '-'
                mfc = color


            cell.get_text().set_text('')

            dx = 0.06

            ax2.plot(
                [x - dx, x + dx], [y, y],
                linestyle=ls, linewidth=1.8, color=color,
                transform=ax2.transAxes, clip_on=False,
            )
            
            ax2.plot(
                x, y,
                marker=marker, markersize=7,
                markerfacecolor=mfc,
                markeredgecolor=color, markeredgewidth=1.8,
                linestyle='none',
                
                transform=ax2.transAxes, clip_on=False,
            )






    # Plot 3: r0=2, varying chi0 for different lengths
    # ax3 = fig.add_subplot(gs[0, 2])
    r2_data = df[df['r0'] == 2]
    r2_max = df_max[df_max['r0'] == '2']
    print(r2_data)
    print(r2_max)
    for i, lens in enumerate(sorted(length, key=int)):
        subset = r2_data[r2_data['length'] == int(lens)]
        chi0_vals = subset['chi0'].values
        stresses = subset['CRSS'].values
        
        # Sort by chi0
        sorted_data = sorted(zip(chi0_vals, stresses), key=lambda x: int(x[0]))
        chi0_vals, stresses = zip(*sorted_data)
        chi0_vals = [int(x) for x in chi0_vals]
        stresses = [x/0.816 for x in stresses]
        
        symbols = ['o', 's', '^']
        ax3.plot(chi0_vals, stresses, symbols[i]+'-', color=colors[i], 
                label=rf'$L = {lens}b$', linewidth=2.5, markersize=8,
                markerfacecolor='none', markeredgewidth=2, markeredgecolor=colors[i])
        # for _, row in r2_max[r2_max['length'] == str(lens)].iterrows():
        #     print(lens, int(row['chi0']), row['max_stress'])
            # ax3.plot(int(row['chi0']), row['max_stress'], 'X', color=colors[i], 
            #          markersize=10, markerfacecolor=colors[i], markeredgewidth=2, markeredgecolor='black',
            #          label=f" Max Stress ({lens}b)" if _ == 0 else "")

    ax3.set_xlabel(r'$\chi_0(\times 10^{-2})$'  )
    ax3.set_ylabel('CRSS (MPa)'  )
    # ax3.set_title(r'$r_c$ = 2b'  , pad=20)

    ax3.grid(True, alpha=0.3, linestyle='--')
    ax3.set_xlim(0.5, 5.5)

    # Add subplot labels (a), (b), (c)
    # for i, ax in enumerate([ax1, ax2, ax3]):
    #     ax.text(-0.1, 1.05, f'({chr(97+i)})', transform=ax.transAxes, 
    #             fontsize=18  , va='bottom', ha='right')
    #     ax.legend(frameon=True, fancybox=True, shadow=True, loc='best', ncol=1, columnspacing=0.8,handletextpad=0.3)
    #     # Improve tick formatting
    #     ax.tick_params(axis='both', which='major', length=6, width=1.5)
    #     ax.tick_params(axis='both', which='minor', length=3, width=1)
        
    #     # Format y-axis to show values in scientific notation if needed
    #     ax.ticklabel_format(style='plain', axis='y')

    # plt.tight_layout()

    # # Save in multiple formats for flexibility
    # plt.savefig('CRSS_analysis.png', dpi=300, bbox_inches='tight', 
    #             facecolor='white', edgecolor='none')
    # plt.savefig('max_stress_analysis.pdf', dpi=300, bbox_inches='tight', 
    #             facecolor='white', edgecolor='none')
    # plt.savefig('max_stress_analysis.eps', dpi=300, bbox_inches='tight', 
    #             facecolor='white', edgecolor='none')

    # plt.show()

    # Print summary for the paper
    print("\n📋 Summary for Publication:")
    print(f"Total simulations analyzed: {len(df)}")
    print(f"Parameter ranges:")
    print(f"  - Length: {sorted([int(x) for x in length])}b")
    print(f"  - r₀: {sorted([int(x) for x in r0])}b") 
    print(f"  - χ₀: {[f'0.0{x}' for x in sorted([int(x) for x in chi0])]}")
    print(f"Max stress range: {df['CRSS'].min():.1f} , {df['CRSS'].max():.1f} MPa")



    repulsive_force, distance = convert_series(n_files=100, folder="./800_2_5_FRsource/OUTPUT228_Force", prefix="Exstress")

    # Plot force vs distance
    ax4 = fig.add_subplot(gs[1, 1])
    # plt.plot(distance, repulsive_force, 'o-', label="Force vs Distance")
    # plt.xlabel("Distance (d)")
    # plt.ylabel("Repulsive Force")
    # plt.title("Force vs Distance")
    # plt.legend()
    # plt.grid(True)
    # plt.savefig("force_vs_distance.png", dpi=300)
    # plt.show()

try:
    # Reuse your earlier function; adjust folder/prefix/n_files as needed
    # repulsive_force, distance = convert_series(
    #     n_files=800,
    #     folder="./OUTPUTH_228_Force",
    #     prefix="Exstress"
    # )

    # Clean & sort
    m = np.isfinite(distance) & np.isfinite(repulsive_force)
    d = np.asarray(distance)[m]
    f = np.asarray(repulsive_force)[m]
    order = np.argsort(d)
    d = d[order]; f = f[order]

    kappa = curvature_from_midpoint_deflection(d, L=800.0)  # 1/b if d in b

    # Sort by curvature for a tidy line
    order = np.argsort(kappa)
    kappa = kappa[order]
    f = f[order]
    # Plot with the same palette (single series -> choose colors[1] = black)
    ax4.plot(
        kappa, f/1E6, 'o-',
        color=colors[1],
        # label="Force vs Curvature",
        linewidth=2.5, markersize=4,
        markerfacecolor='white',
        markeredgewidth=2, markeredgecolor=colors[1]
    )

    ax4.set_xlabel(r"Curvature $(1/b)$")
    ax4.set_ylabel("H-Induced Force on\nDislocation Midpoint (MPa $\\times$ b$^{2}$)")

    # ax4.set_title("Force vs Curvature", pad=20)
    ax4.grid(True, alpha=0.3, linestyle='--')
except Exception as e:
    ax4.text(0.5, 0.5, "Force–curvature data unavailable", ha='center', va='center', transform=ax4.transAxes)
    print(f"⚠️ Could not plot force–distance: {e}")

# ---------- subplot labels & legends (now 4 panels) ----------
for i, ax in enumerate([ax2, ax1, ax3, ax4]):
    ax.text(-0.1, 1.05, f'({chr(97+i)})', transform=ax.transAxes,
            fontsize=18, va='bottom', ha='right')
    if ax == ax3:
        ax.legend(frameon=True, fancybox=False, shadow=True, 
                loc='upper left', bbox_to_anchor=(0.02, 0.9), 
                ncol=1, columnspacing=0.8, handletextpad=0.3)
    elif ax == ax1:
        ax.legend(frameon=True, fancybox=False, shadow=True, loc='best',
                ncol=1, columnspacing=0.8, handletextpad=0.3)
    ax.tick_params(axis='both', which='major', length=6, width=1.5)
    ax.tick_params(axis='both', which='minor', length=3, width=1)
    ax.ticklabel_format(style='plain', axis='y')
    # if ax in [ ax2]:
    #     ax.legend(frameon=True, fancybox=True, shadow=True, loc='best',
    #             ncol=2, columnspacing=0.8, handletextpad=0.3)

plt.tight_layout()

# Save
plt.savefig('CRSS_analysis_with_force2.png', dpi=300, bbox_inches='tight',
            facecolor='white', edgecolor='none')