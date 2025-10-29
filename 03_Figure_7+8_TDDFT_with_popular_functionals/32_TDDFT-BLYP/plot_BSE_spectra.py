import matplotlib.pyplot as plt
import pandas as pd
# Import package for cartesian product of lists
import itertools

from plotting.ribbon_plotting import extract_peaks_cutoffs, plot_peak_trends
from utils.utils import rel_path
from plotting.custom_color_palettes import *

plt.style.use("plotting.matplotlibrc")

# Main processing loop
def process_spectra(ribbon_lens, eta, xlim, num_peaks, cutoffs=[10, 20, 40, 80],
                    out_suffix="_all_cutoffs", flag_TDA=None,
                    slice_fit = slice(3,None), num_indices_fit=3, skip_fit=False):
    palette = plt.get_cmap("tab10").colors
    if flag_TDA is None:
        flags_TDA = ["TDA", "ABBA"]
    else:
        flags_TDA = [flag_TDA]
    if skip_fit:
        additional_options = list(itertools.product((True, False), [None]))
    else:
        additional_options = list(itertools.product([True, False], [None, 1, 2]))
    for flag_TDA in flags_TDA:
        for (zoom, fixed_power) in additional_options:
            peak_pos_cutoffs = pd.DataFrame(columns=["Length", "Cutoff", "Peak index", "Peak frequency"])
            dict_cutoff = {cutoff_virt: {"label": f"{cutoff_virt} eV", 
                                         "color": palette[i]
                                         } 
                        for i, cutoff_virt in enumerate(cutoffs)}
            labels = [dict_cutoff[cutoff_virt]["label"] for cutoff_virt in cutoffs]
            
            # Extract peaks and plot spectra
            peak_pos_cutoffs = extract_peaks_cutoffs(rel_path("./*"), ribbon_lens, eta, xlim, 
                                                    flag_TDA, dict_cutoff, labels, 
                                                    num_peaks, peak_pos_cutoffs,
                                                    out_suffix=out_suffix)
            
            # Plot trends
            plot_peak_trends(peak_pos_cutoffs, xlim, flag_TDA, num_indices_fit, slice_fit,
                            out_suffix=out_suffix, zoom=zoom, fixed_power=fixed_power, skip_fit=skip_fit)

# Parameters
ribbon_lens = list(range(2, 7))
eta = 0.05
xlim = (2, 5)
num_peaks = 5

# Process spectra and plot results
process_spectra(ribbon_lens, eta, xlim, num_peaks,
                skip_fit=True)
process_spectra(ribbon_lens, eta, xlim, num_peaks, flag_TDA="TDA+ABBA",
                skip_fit=True)
process_spectra(list(range(7, 14)), eta, xlim, num_peaks, cutoffs=[10], out_suffix="_10eV_TDA+ABBA",
                flag_TDA="TDA+ABBA",
                skip_fit=True)
process_spectra(list(range(2, 14)), eta, xlim, num_peaks, cutoffs=[10], 
                out_suffix="_10eV", 
                num_indices_fit = 3, slice_fit = slice(3, None),
                skip_fit=True)