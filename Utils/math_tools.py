# -*- coding: utf-8 -*-
"""
Created on Sat Nov 15 20:40:38 2025

@author: Dario
"""
import numpy as np
import numpy.ma as ma

# Utils/math_tools.py

# %% Analysis functions from general functions

def log10_masking(arr):
    # Mask non-positive values to avoid NaNs when Log10 is applied
    masked_arr = ma.masked_less_equal(arr, 0)
    return ma.log10(masked_arr)


def calculate_Io(y_values, record_length=10e+3, percentage_signal=0.08):
    # default uses the 8% of signal, trigger is usually set at 10%
    pre_trigger = int( percentage_signal * record_length ) 
    return np.mean(y_values[:pre_trigger])


def calculate_abs(Io, y_values):
    return log10_masking(Io / y_values)


def smoothNsubsample(data, window_size):
    # Moving average smoothing (low-pass filter)
    smooth_data = np.convolve(data, np.ones(window_size)/window_size, mode='same')  # mode 'valid' reduces the points

    # Downsample: keep every window_size-th point of the smoothed signal
    subsample_factor = window_size  # Same factor used for the smoothing to reduce values 
    subsampled_data = subsample(smooth_data, subsample_factor)
    return subsampled_data


def subsample(data, factor):
    # Take every 'factor'-th sample
    return data[::factor]


 #%% Matrices cutoff functions  from general functions
def get_cutoffs(default_min=0, default_max=1e-3):
    """
    Ask the user for min and max cutoff values.
    Falls back to defaults if input is empty or invalid.
    """
    try:
        min_val = input(f"Enter minimum cutoff (default {default_min:.1e}): ")
        min_val = float(min_val) if min_val.strip() else default_min
    except ValueError:
        print("Invalid input, using default minimum.")
        min_val = default_min

    try:
        max_val = input(f"Enter maximum cutoff (default {default_max:.1e}): ")
        max_val = float(max_val) if max_val.strip() else default_max
    except ValueError:
        print("Invalid input, using default maximum.")
        max_val = default_max

    return min_val, max_val


def cut_matrix(matrix, min_val, max_val):
    """
    Keep values inside [min_val, max_val] and set others to 0.
    """
    return np.where((matrix >= min_val) & (matrix <= max_val), matrix, 0)


def cut_matrix_with_mask(target_matrix, reference_matrix, min_val, max_val):
    """
    Cut target_matrix using the mask derived from reference_matrix.
    Values in target_matrix are kept only where reference_matrix
    lies within [min_val, max_val].
    """
    mask = (reference_matrix >= min_val) & (reference_matrix <= max_val)
    
    return np.where(mask, target_matrix, 0)