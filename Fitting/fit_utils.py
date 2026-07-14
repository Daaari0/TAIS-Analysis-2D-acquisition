# -*- coding: utf-8 -*-
"""
Created on Sat Nov 15 11:37:30 2025

@author: Dario
"""

# Fitting/fit_utils.py

import ast
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
from tkinter import filedialog


from Utils.user_n_files_utils import (ask_User,
                                        get_user_input,
                                        extract_signal_from_csv,
                                        extract_parameters_from_csv
                                        )

from Utils.math_tools import (calculate_Io,
                                calculate_abs,
                                smoothNsubsample, 
                                subsample
                                )

from settings import ( A_first_guess, 
                                x0_first_guess, 
                                tau_first_guess, 
                                y0_first_guess,
                                A_bounds, 
                                x0_bounds, 
                                tau_bounds, 
                                y0_bounds, 
                                default_x0_fit_start, 
                                default_subsample_factor
                                )


def exp_decay(x, A, x0, tau, y0):
    return A * np.exp(-(x - x0) / tau) + y0


def fit_exp_decay(x, abs_values, p0, bounds):
    # popt,pcov =curve_fit(model_f,x_data,y_data, p0=[par1_guess,par2_guess,par3_guess])
    # popt is a array of the optimal parameters
    # pcov is the covariance matrix of the parameters,
    # the sigma for each parameter is the sqrt of the values on the diagonal
    popt, pcov = curve_fit(exp_decay, x, abs_values,  p0, bounds=bounds)
    residuals = abs_values - exp_decay(x, *popt)
    ss_res = np.sum(residuals**2)
    ss_tot = np.sum((abs_values - np.mean(abs_values))**2)
    r_squared = 1 - (ss_res / ss_tot)
    return popt, r_squared


def calc_r_squared(x_combined, y_combined, combined_model, params):
    residuals = y_combined - combined_model(x_combined, *params)
    ss_res = np.sum(residuals**2)
    ss_tot = np.sum((y_combined - np.mean(y_combined))**2)
    r_squared = 1 - (ss_res / ss_tot)
    return r_squared

def prepare_common_fit_environment(path, files):
    YesBaseline = ask_User('Want to substract BASELINE?')
    y_baseline = None
    if YesBaseline:
        print('\nSelecting BASELINE folder')
        file_path = filedialog.askopenfilename()
        y_baseline = extract_signal_from_csv(file_path)
    else:
        print('\nNo Baseline will be use.')

    x0_fit_start = get_user_input(
        f"Enter x0_fit_start in us (default is {default_x0_fit_start}): ",
        default_x0_fit_start, min_val=0)

    IsSubsampled = ask_User('Want to subsample the data?')
    if IsSubsampled:
        subsample_factor = int(get_user_input(
            f"Enter subsample_factor (default is {default_subsample_factor}): ",
            default_subsample_factor, min_val=1))
    else:
        subsample_factor = default_subsample_factor

    acq_params = extract_parameters_from_csv(path + files[0])
    timeStart = float(acq_params['timeStart'])
    timeStop = float(acq_params['timeStop'])
    # time_scale_oscilloscope = float(acq_params['TIME_DIV'])
    number_of_points = int(acq_params['RecordLength'])

    x = np.linspace(timeStart, timeStop, number_of_points) * 1e+6
    x_interval_fit = x[x >= x0_fit_start]
    
    print(f"\n\tx0_fit_start: {x0_fit_start}, subsample_factor: {subsample_factor}")

    wants_to_plot = ask_User('Do you want to plot data and fits?')

    return {
        "path": path,
        "files": files,
        "YesBaseline": YesBaseline,
        "y_baseline": y_baseline,
        "x0_fit_start": x0_fit_start,
        "IsSubsampled": IsSubsampled,
        "subsample_factor": subsample_factor,
        "x": x,
        "x_interval_fit": x_interval_fit,
        "number_of_points": number_of_points,
        "wants_to_plot": wants_to_plot
    }


def preprocess_file(path, file, baseline, x, x0_fit_start, subsample_factor, x_interval_fit, number_of_points, subsampled):
    """Load and preprocess a single file for fitting."""
    y_values = extract_signal_from_csv(path + file)
    if baseline is not None:
        y_values = y_values - baseline

    acq_params = extract_parameters_from_csv(path + file)
    stage_position = tuple(map(float, ast.literal_eval(acq_params['Stage position (x,z)'])))

    Io = calculate_Io(y_values, record_length=number_of_points)
    abs_values = calculate_abs(Io, y_values)

    if subsampled:
        abs_fit_values = smoothNsubsample(abs_values[x >= x0_fit_start], subsample_factor)
        x_fit_values = subsample(x_interval_fit, subsample_factor)
    else:
        abs_fit_values = abs_values[x >= x0_fit_start]
        x_fit_values = x_interval_fit

    return stage_position, Io, abs_fit_values, x_fit_values




def build_initial_guess_and_bounds(n_curves=1):
    """Construct initial guesses and bounds for fitting."""
    initial_guess = [A_first_guess] * n_curves + [x0_first_guess] * n_curves + [tau_first_guess] + [y0_first_guess] * n_curves
    lower_bounds = [A_bounds[0]] * n_curves + [x0_bounds[0]] * n_curves + [tau_bounds[0]] + [y0_bounds[0]] * n_curves
    upper_bounds = [A_bounds[1]] * n_curves + [x0_bounds[1]] * n_curves + [tau_bounds[1]] + [y0_bounds[1]] * n_curves
    return initial_guess, (lower_bounds, upper_bounds)