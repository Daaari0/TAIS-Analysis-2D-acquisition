# -*- coding: utf-8 -*-
"""
Global fit analysis module

Created on Sat Nov 15 11:13:34 2025
@author: Dario
"""
# Fitting/Global_fit.py

import numpy as np
from scipy.optimize import curve_fit
from glob import glob

from Fitting.fit_utils import (
                                preprocess_file, 
                                # plot_fit_results,
                                build_initial_guess_and_bounds,
                                exp_decay, 
                                # fit_exp_decay,
                                calc_r_squared,  
                                prepare_common_fit_environment
                                )

from Utils.user_n_files_utils  import select_folder
from Utils.plots_utils import plot_fit_results


def combined_model(x, *params, length_x_interval_fit):
    """Combined exponential decay model for multiple curves."""
    n_curves = (len(params) - 1) // 3
    x_fit = x[:length_x_interval_fit]
    tau = params[2 * n_curves]

    y = np.zeros_like(x)
    for i in range(n_curves):
        A = params[i]
        x0 = params[n_curves + i]
        y0 = params[2 * n_curves + 1 + i]

        segment = slice(i * len(x_fit), (i + 1) * len(x_fit))
        y[segment] = exp_decay(x[segment], A, x0, tau, y0)

    return y


def fit_exponential_decay(x, y, p0, bounds, length_x_interval_fit):
    """Fit combined exponential decay model to data."""
    params, covariance = curve_fit(
        lambda x, *p: combined_model(x, *p, length_x_interval_fit=length_x_interval_fit),
        x, y, p0, bounds=bounds
    )
    r_squared = calc_r_squared(
        x, y,
        lambda x, *p: combined_model(x, *p, length_x_interval_fit=length_x_interval_fit),
        params
    )
    return params, r_squared

#%% ANALYSIS part
def global_fit_main(fit_env_settings):
    """Perform global fit analysis across multiple files."""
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

    stage_positions, y_data_list, Io_list = [], [], []

    # Initial guesses and bounds (shared util)
    initial_guess, bounds = build_initial_guess_and_bounds(n_curves=len(files))

    # Process files
    for file in files:
        stage_pos, Io, abs_fit_values, x_fit_values = preprocess_file(
            path, file, baseline, x, x0_fit_start, subsample_factor,
            x_interval_fit, number_of_points, subsampled
        )
        stage_positions.append(stage_pos)
        y_data_list.append(abs_fit_values)
        Io_list.append(Io)

    length_x_interval_fit = len(x_fit_values)

    # Combine data
    x_combined = np.tile(x_fit_values, len(files))
    y_combined = np.concatenate(y_data_list)

    # Fit
    print('\nStarting the FIT...')
    params, r_squared = fit_exponential_decay(
        x_combined, y_combined, p0=initial_guess,
        bounds=bounds, length_x_interval_fit=length_x_interval_fit
    )
    print('\n\tDone.')

    # Extract parameters
    n_curves = (len(params) - 1) // 3
    A_fit = params[:n_curves]
    x0_fit = params[n_curves:2 * n_curves]
    tau_fit = params[2 * n_curves]
    y0_fit = params[2 * n_curves + 1:]

    # Print summary
    print(f"\nFitted parameters:\n "
          f"A={A_fit} \n\n x0={x0_fit}"
          f"\n\n tau={tau_fit:.3f}"
          f"\n R²={r_squared:.3f}\n")

    # Plot results if requested
    if wants_to_plot:
        for i, file in enumerate(files):
            plot_fit_results(
                x_fit_values, y_data_list[i], file,
                A_fit[i], x0_fit[i], tau_fit, y0_fit[i], r_squared
            )

    return stage_positions, Io_list, A_fit, x0_fit, tau_fit, r_squared


if __name__ == "__main__":
    path = select_folder()
    pathNfiles = glob(path + '*.txt')
    files = [file[len(path):] for file in pathNfiles]
    sorted_file_names = sorted(files, key=lambda x: int(''.join(filter(str.isdigit, x))))
    fit_env_settings = prepare_common_fit_environment(path, sorted_file_names)
    global_fit_main(fit_env_settings)