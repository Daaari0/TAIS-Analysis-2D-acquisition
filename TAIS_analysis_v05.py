# -*- coding: utf-8 -*-
"""
Created on Tue Mar 21 9:55:42 2025

@author: Dario
"""

#TAIS_analysis_v05.py

# from tkinter import filedialog
from glob import glob
import pandas as pd

from Utils.user_n_files_utils import ask_User,  select_folder

from Utils.plots_utils import (get_heatmap_matrix_from_data,
                                           plot_heatmap,
                                           saving_imgs
                                           )
from Utils.math_tools import (cut_matrix,
                                          cut_matrix_with_mask,
                                          get_cutoffs
                                          )

from Fitting.fit_utils import prepare_common_fit_environment
from Fitting.Independent_fit import independent_fit_main
from Fitting.Global_fit import global_fit_main


global A_matrix, Io_matrix, tau_matrix


def main():
    global A_matrix, Io_matrix, tau_matrix
    print('\n!Important!\tSee file SETTINGS.py for parameters\n\t\t\t before starting the analysis')

    # DATA selection
    path = select_folder()

    pathNfiles = glob(path+'*.csv')  # reads all files in that selected folder with extension csv and store their names
    files = [file[len(path):] for file in pathNfiles]
    # sorting files by their name according to the number, not alphabetically as default
    sorted_file_names = sorted(files, key=lambda x: int(''.join(filter(str.isdigit, x))))

    # %%  FIT ANALYSIS

    # Common Fit Environment SETTINGS
    fit_env_settings = prepare_common_fit_environment(path, sorted_file_names)

    # Type of FIT
    IsGlobal = ask_User('Want to GLOBAL-fit the data?')
    if IsGlobal:
        type_Fit = 'Global - shared tau'
        print(f'\nFit mode is {type_Fit}')
        stage_positions, Io, A, x0, tau, r_squared = global_fit_main(fit_env_settings)
    else:
        type_Fit = 'Indipendent'
        print(f'\nFit mode is {type_Fit}')
        Io, filename, tau, A, x0, r_squared = [], [], [], [], [], []
        stage_positions, Io, results = independent_fit_main(fit_env_settings)

        # Data Organization in lists
        for result in results:
            filename.append(result[0])
            tau.append(result[1])
            A.append(result[2])
            x0.append(result[3])
            r_squared.append(result[4])

    # %% DATA VISUALIZATION

    # Building the axes labels for heatmaps
    A_heatmap_matrix, x, z = get_heatmap_matrix_from_data(values=A, positions=stage_positions)
    Io_heatmap_matrix, x, z = get_heatmap_matrix_from_data(values=Io, positions=stage_positions)
    if not IsGlobal:
        tau_heatmap_matrix, x, z = get_heatmap_matrix_from_data(values=tau, positions=stage_positions)

    # Plotting heatmaps
    # Amplitudes
        plot_heatmap(A_heatmap_matrix, x, z, 'Amplitude', 'RdYlBu',
                 fontsize=12, scientific=True, unit='ΔAo',
                 decimals=2, max_ticks=10)
    # Lifetimes
    if not IsGlobal:
         plot_heatmap(tau_heatmap_matrix, x, z, 'Lifetime', 'RdYlBu',
                     fontsize=12, scientific=True, unit='Lifetime (μs)',
                     decimals=2, max_ticks=10)
    # Intensities
    plot_heatmap(Io_heatmap_matrix, x, z, 'Transmitted Intensity', 'RdYlBu',
                 fontsize=12, scientific=True, unit='Signal (V)',
                 decimals=2, max_ticks=10)

    # cut-off maps
    isYes = ask_User('Do you want to CUT-OFF some tau/A/Io values considerig the A-map?')
    if isYes:
        UserHappy = False
        while not UserHappy:
            # if the values in the A_matrix is bigger than the user-defined cutoff, then it'll be set to zero
            A_low_cutoff, A_high_cutoff = get_cutoffs()

            A_matrix_cut = cut_matrix(A_heatmap_matrix,
                                      min_val=A_low_cutoff, max_val=A_high_cutoff)
            plot_heatmap(A_matrix_cut, x, z,
                         f'Amplitude - w/Ampl-CUTOFFs = [{A_low_cutoff:.1e}, {A_high_cutoff:.1e}]',
                         'RdYlBu', scientific=True, fontsize=10, unit='ΔAo')

            if not IsGlobal:
                # the cutoff done on the amplitudes is then used for cutting off the taus values
                tau_matrix_cut = cut_matrix_with_mask(
                    tau_heatmap_matrix, A_heatmap_matrix,
                    min_val=A_low_cutoff, max_val=A_high_cutoff)
                plot_heatmap(tau_matrix_cut, x, z,
                             f'Lifetime - w/Ampl-CUTOFFs = [{A_low_cutoff:.1e}, {A_high_cutoff:.1e}]',
                             'RdYlBu', scientific=True, fontsize=10,  unit='Lifetime (μs)')

            # the cutoff done on the amplitudes is then used for cutting off the intensity values
            Io_matrix_cut = cut_matrix_with_mask(
                Io_heatmap_matrix, A_heatmap_matrix,
                min_val=A_low_cutoff, max_val=A_high_cutoff)

            plot_heatmap(Io_matrix_cut, x, z,
                         f'Transmitted Intensity - w/Ampl-CUTOFFs = [{A_low_cutoff:.1e}, {A_high_cutoff:.1e}]',
                         'RdYlBu', scientific=True, fontsize=10,  unit='Signal (V)')

            UserHappy = ask_User('Happy with the cutoff selected?')

    # %% DATA STORAGE

    # saving for origin format: col Files, col Io, col A, col x0, col tau and col r_squared (all the same)
    isYes = ask_User('Do you want to save an Origin-like table?')
    if isYes:
        # creating the axes
        x_axis = [stage_positions[i][0] for i in range(len(stage_positions))]
        z_axis = [stage_positions[i][1] for i in range(len(stage_positions))]

        originData = pd.DataFrame({'Filename': sorted_file_names,
                                   'x (mm)': x_axis, 'z (mm)': z_axis,
                                   'Io': Io, 'A': A,  'tau': tau, 'x0': x0, 'r_squared': r_squared})
        originData.to_csv(path+f'Results_OriginLab_style_Fit_{type_Fit}.txt', index=False, header=True, sep=',')
        print('\n Data saved. \n\tYou will find tem in the same folder selected before for the data')

    # Save DataFrames to text file (e.g. to be opened with Matlab)
    isYes = ask_User('Do you want to save an "A" , "Tau" and an "Io" matrix/heatmap-like table?')
    if isYes:
        pd.DataFrame(A_heatmap_matrix).to_csv(path+'A_matrix.txt', index=False, header=False, sep=',')
        pd.DataFrame(Io_heatmap_matrix).to_csv(path+'Io_matrix.txt', index=False, header=False, sep=',')
        if not IsGlobal:
            pd.DataFrame(tau_heatmap_matrix).to_csv(path+'tau_matrix.txt', index=False, header=False, sep=',')

        print('\n Data saved. \n\tYou will find tem in the same folder selected before for the data')

    # Saving the Lifetimes imgs as png and 8 bit png for ImageJ analysis
    isYes = ask_User('Do you want to save an 8-bit images? (cut-offed matrices)')
    if isYes:
        saving_imgs(A_matrix_cut, path, 'amplitude')
        if not IsGlobal:
            saving_imgs(tau_matrix_cut, path, 'lifetime')


if __name__ == "__main__":
    main()