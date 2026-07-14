# -*- coding: utf-8 -*-
"""
Independent fit analysis module

Created on Sat Nov 15 11:24:51 2025
@author: Dario
"""
# Fitting/Independent_fit.py

# import numpy as np
from glob import glob

from Utils.user_n_files_utils import  select_folder
from Utils.plots_utils import plot_fit_results

from Fitting.fit_utils import (
                                preprocess_file,
                                # plot_fit_results,
                                build_initial_guess_and_bounds,
                                # exp_decay, 
                                fit_exp_decay,
                                # calc_r_squared,  
                                prepare_common_fit_environment
                                )


def independent_fit_main(fit_env_settings):
    """Perform independent exponential decay fits for each file."""
    path = fit_env_settings["path"]
    files = fit_env_settings["files"]
    baseline = fit_env_settings["y_baseline"] if fit_env_settings["YesBaseline"] else None
    x0_fit_start = fit_env_settings["x0_fit_start"]
    subsampled = fit_env_settings["IsSubsampled"]
    subsample_factor = fit_env_settings["subsample_factor"]
    x = fit_env_settings["x"]
    x_interval_fit = fit_env_settings["x_interval_fit"]
    number_of_points = fit_env_settings["number_of_points"]
    wants_to_plot = fit_env_settings["wants_to_plot"]

    Io_list, stage_positions_list, results = [], [], []

    # Initial guesses and bounds (shared util, n_curves=1 for independent fits)
    initial_guess, bounds = build_initial_guess_and_bounds(n_curves=1)

    print('\nStarting the FIT...')
    for file in files:
        stage_pos, Io, abs_fit_values, x_fit_values = preprocess_file(
            path, file, baseline, x, x0_fit_start, subsample_factor,
            x_interval_fit, number_of_points, subsampled
        )
        stage_positions_list.append(stage_pos)
        Io_list.append(Io)

        try:
            (A, x0, tau, y0), r_squared = fit_exp_decay(x_fit_values, abs_fit_values, initial_guess, bounds)
        except RuntimeError:
            A, x0, tau, y0, r_squared = None, None, None, None, None

        if wants_to_plot and A is not None:
            plot_fit_results(x_fit_values, abs_fit_values, file, A, x0, tau, y0, r_squared)
        elif A is None:
            print(f'\nError fitting {file}: A value not found')

        results.append((file, tau, A, x0, r_squared))

    print('\n\tDone.')
    print("File\t\tTau\t\tA\t\tx0\t\tR^2")
    for file, tau, A, x0, r_squared in results:
        if tau is not None:
            print(f"{file}\t{tau:.5f}\t{A:.5f}\t{x0:.5f}\t{r_squared:.3f}")
        else:
            print(f"{file}\tND")

    return stage_positions_list, Io_list, results


if __name__ == "__main__":
    path = select_folder()
    pathNfiles = glob(path + '*.txt')
    files = [file[len(path):] for file in pathNfiles]
    sorted_file_names = sorted(files, key=lambda x: int(''.join(filter(str.isdigit, x))))
    fit_env_settings = prepare_common_fit_environment(path, sorted_file_names)
    independent_fit_main(fit_env_settings)