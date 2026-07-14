# -*- coding: utf-8 -*-
"""
Created on Sat Nov 15 20:34:28 2025

@author: Dario
"""
# Utils/plots_utils.py


import seaborn as sns
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.ticker as ticker
from PIL import Image

from Fitting.fit_utils import exp_decay


# %% Visualization functions from genral function

def get_heatmap_matrix_from_data(values, positions):
    """Build the heatmap amtrix with the stage positions 
    and the values of amplitude, Io o any array of interest"""

    # Extract unique x and z values
    x_vals = sorted(set(pos[0] for pos in positions))
    z_vals = sorted(set(pos[1] for pos in positions))

    # Create a grid initialized with NaNs
    heatmap_matrix = np.full((len(z_vals), len(x_vals)), np.nan)

    # Fill the matrix with values
    for (x, z), val in zip(positions, values):
        x_idx = x_vals.index(x)
        z_idx = z_vals.index(z)
        heatmap_matrix[z_idx, x_idx] = val

    return heatmap_matrix, x_vals, z_vals


def heatmap2Colors(dataMatrix, x, y, title, colors):
    # colors = ["black", "white"]
    colormap = LinearSegmentedColormap.from_list("custom_white_black", colors)
    sns.heatmap(dataMatrix, xticklabels=x, yticklabels=y,  annot=False, cmap=colormap)
    # annot=True shows the value in each pixel
    # linewidths=0.5, linecolor='black' creates a black border to each pixel
    plt.title(title+' Heatmap')
    plt.xlabel('x (mm)')
    plt.ylabel('z (mm)')
    plt.show()


def plot_heatmap(dataMatrix, x, z, title, colormap,
                 fontsize=12, scientific=True, unit=None,
                 decimals=2, max_ticks=10):

    # Plot heatmap without forcing tick labels
    ax = sns.heatmap(dataMatrix, cmap=colormap, cbar=True,
                     xticklabels=False, yticklabels=False)

    plt.title(title)
    plt.xlabel('x (mm)')
    plt.ylabel('z (mm)')

    # --- Set axis limits to real values ---
    ax.set_xlim(0, len(x))
    ax.set_ylim(0, len(z))

    # --- Replace ticks with evenly spaced real values ---
    ax.set_xticks(np.linspace(0.5, len(x)-0.5, max_ticks))  # center of cells
    ax.set_xticklabels(np.linspace(x[0], x[-1], max_ticks).round(decimals))

    ax.set_yticks(np.linspace(0.5, len(z)-0.5, max_ticks))
    ax.set_yticklabels(np.linspace(z[0], z[-1], max_ticks).round(decimals))

    # --- Colorbar formatting ---
    cbar = ax.collections[0].colorbar
    if scientific:
        cbar.formatter = ticker.ScalarFormatter(useMathText=True)
        cbar.formatter.set_powerlimits((-2, 2))
    else:
        cbar.formatter = ticker.FuncFormatter(lambda val, _: f"{val:.{decimals}f}")
    cbar.update_ticks()
    cbar.ax.tick_params(labelsize=fontsize)

    if unit:
        cbar.set_label(unit, fontsize=fontsize, rotation=90, labelpad=10)

    plt.show()


def saving_imgs(matrix, path, name):
    # creting the plots
    fig, ax = plt.subplots()
    cax = ax.imshow(matrix, cmap='hot', interpolation='nearest')
    # Add colorbar
    fig.colorbar(cax)
    # Saving the img with axes and colorbar
    plt.savefig(path+name+' heatmap.png', format='png', bbox_inches='tight', pad_inches=0)

    # Saving the img withOUT axes and colorbar
    fig, ax = plt.subplots()
    plt.imshow(matrix, cmap='hot', interpolation='nearest')
    # without axes
    plt.axis('off')  # Turn off the axis
    plt.savefig(path+name+' heatmap_clean.png', format='png', bbox_inches='tight', pad_inches=0)

    # Open the saved heatmap without axes and convert it to 8-bit grayscale
    image = Image.open(path+name+' heatmap_clean.png').convert('L')

    # Saving the image in 8-bit format
    image.save(path+name+' heatmap_8bit.png')

# %% fitting plots


def plot_fit_results(x_fit_values, y_values, file_label, A, x0, tau, y0, r_squared=None):
    """Plot fitted curve against experimental data."""
    plt.figure()
    plt.scatter(x_fit_values, y_values, s=10, label=f'Data {file_label}')
    plt.plot(
        x_fit_values,
        exp_decay(x_fit_values, A, x0, tau, y0),
        linestyle='--', color='red',
        label=f'Fit (tau={tau:.2f} A={A:.1e})'
              + (f"\n→ R²={r_squared:.3f}" if r_squared is not None else "")
    )
    plt.xlabel('Time (us)')
    plt.ylabel('ΔA')
    plt.title('ABS Curve and Fit')
    plt.legend()
    plt.show()