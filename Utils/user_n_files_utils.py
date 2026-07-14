# -*- coding: utf-8 -*-
"""
Created on Sat Nov 15 20:38:16 2025

@author: Dario
"""
# Utils/user_n_files_utils.py


from tkinter import filedialog
import numpy as np

# %% Generic function, files & user handling from general functions


def ask_User(question):
    while True:
        yesORnot = input('\n'+'------------------------------------------\n'+question+'\ty/n:\t')
        answer = yesORnot_to_boolean(yesORnot)
        if answer is not None:
            break  # Break the loop if a valid choice is made
    return answer


def yesORnot_to_boolean(yesORnot):
    if yesORnot == 'Y' or yesORnot == 'y':
        boolean_choice = True
        print('\tYou declared you want to.')
    elif yesORnot == 'n' or yesORnot == 'N':
        boolean_choice = False
        print('\tYou declared you DON\'T want to.')
    else:
        boolean_choice = None
        print('\tInvalid input. Please enter Y/y or N/n.')
    return boolean_choice


def select_folder():
    input('\n\nPress ENTER to select the data folder')
    folder = filedialog.askdirectory(initialdir="/")  # allows to select a folder from a window
    print('\n>Folder selected:')
    print(folder)
    adress = ''
    # the selected folder is "translated" in the adress/path of it
    return adress + folder+'\\'


def extract_signal_from_csv(filepath):
    """
    Reads a CSV-like file and extracts the signal data following the 'Signal (V)' header.
    Returns:
        List[float]: A list of signal values as floats.
    """
    signal_data = []
    with open(filepath, 'r') as file:
        lines = file.readlines()

        # Find the index of the line containing 'Signal (V)'
        signal_start_index = None
        for i, line in enumerate(lines):
            if line.strip().lower() == 'signal (v)':
                signal_start_index = i + 1
                break

        # If 'Signal (V)' was found, extract the signal values
        if signal_start_index is not None:
            for line in lines[signal_start_index:]:
                line = line.strip()
                if line:  # Skip empty lines
                    try:
                        signal_data.append(float(line))
                    except ValueError:
                        pass  # Skip lines that can't be converted to float
        else:
            raise ValueError("'Signal (V)' header not found in the file.")

    data = np.array(signal_data)
    return data


def extract_parameters_from_csv(filepath):
    """
    Reads a CSV-like file and extracts all parameters before the 'Signal (V)' header.
    Returns:
        Dict[str, str]: A dictionary of parameter names and their values.
    """
    parameters = {}
    with open(filepath, 'r') as file:
        for line in file:
            line = line.strip()
            if line.lower() == 'signal (v)':
                break  # Stop reading once we reach the signal data
            if '=' in line:
                key, value = line.split('=', 1)
                parameters[key.strip()] = value.strip()

    return parameters


def get_user_input(prompt, default, value_type=float, min_val=None, max_val=None):
    while True:
        user_input = input(prompt)
        if user_input == "":
            return default
        try:
            value = value_type(user_input)
            if min_val is not None and value < min_val:
                print(f"Value must be at least {min_val}. Using default value {default}.")
                return default
            if max_val is not None and value > max_val:
                print(f"Value must be at most {max_val}. Using default value {default}.")
                return default
            return value
        except ValueError:
            print(f"Invalid input. Using default value = {default}.")
            return default