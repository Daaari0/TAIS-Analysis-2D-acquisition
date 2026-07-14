# -*- coding: utf-8 -*-
"""
Created on Wed Feb 19 12:17:17 2025

@author: Dario
"""

#settings.py

# OSCILLOSCOPE-DATA settings
'''timeStart = -10e-06  # taken from file automaticly and replace this value
time_scale_oscilloscope = 10   # time division in us // taken from file and replace this value
# usually i have a record length of 10k # taken from file automaticly and replace this value
number_of_points = 10e-3'''


# General analysis settings
default_subsample_factor = 10
# may be changed by user during analysis

# FIT settings
default_x0_fit_start = 0.8  # in micro-seconds # needed to avoid laser spike in fitting
# may be changed by user during analysis

# Initial guesses and limits for A, x0 and tau
A_first_guess = 2e-4
A_bounds = (-1e-5,  5e-2)

x0_first_guess = 0  # micro-seconds
'''x0_bounds = (x0_first_guess - time_scale_oscilloscope/5, x0_first_guess +
             time_scale_oscilloscope/5)'''
x0_bounds = (-1e-5, 1e-5)

tau_first_guess = 20  # in micro-seconds
tau_bounds = (0, 30)

y0_first_guess = 0
y0_bounds = (-1e-4,  1e-4)

# Cut-off for visualization
default_A_cutoff = 1e-2  # actual value, in the code is A_values > cutoff