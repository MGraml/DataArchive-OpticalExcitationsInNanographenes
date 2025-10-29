from Nanographenes.ribbon_utils import *
import matplotlib.pyplot as plt
plt.style.use("plotting.matplotlibrc")
import scipy.optimize as opt

from plotting.custom_color_palettes import *

plt.rcParams["font.size"] = 22

cycler = ['1f77b4', 'ff7f0e', '2ca02c', 'd62728', '9467bd', '8c564b', 'e377c2', '7f7f7f', 'bcbd22', '17becf']
cycler = ["#"+c for c in cycler]

def lin_func(x,a,b):
    return a*x+b

def plot_scaling(dict_BSE, descriptor):
    df_orb = dict_BSE.data_midx["orbitals"].xs(descriptor,level="Label").unstack("Cutoff")
    fig, ax = plt.subplots(1,1,figsize=(16,9))
    for i, (label, df) in enumerate(df_orb.items()):
        popt, pconv = fit_scaling(df)
        ax.plot(df.index, lin_func(df.index, *popt),linestyle="--",color=cycler[i])
        ax.scatter(df.index, df.values, label=f"Cutoff {label[1]}; a={popt[0]:5.1f}, b={popt[1]:5.1f}",
                color=cycler[i])
    ax.legend()
    ax.set_title(f"Scaling of {descriptor} with cutoff")
    fig.savefig(rel_path(f"BSE_orbitals_{descriptor}.png"))

#Short wrapper around curve_fit to catch NaNs
def fit_scaling(df):
    vals_nans = np.isnan(list(df.values))
    if True in vals_nans:
        fit_max = [i for i, x in enumerate(vals_nans) if x == False]
    else:
        fit_max = list(range(len(df)))
    popt, pconv = opt.curve_fit(lin_func, df.index[fit_max], df.values[fit_max])
    return popt, pconv
    
def extract_reduction_factors(dict_BSE, descriptors=["virt_BSE", "occ_BSE"]):
    scaling_factors = dict()
    for descriptor in descriptors:
        scaling_factors[descriptor] = []
        df_orb = dict_BSE.data_midx["orbitals"].xs(descriptor,level="Label").unstack("Cutoff")
        for i, (cutoff, df) in enumerate(df_orb.items()):
            popt, pconv = fit_scaling(df)
            scaling_factors[descriptor].append((cutoff[1], popt[0], popt[1]))
    #Now calculate the reduction factors
    reduction_per_subspace = dict()
    for descriptor, fits_per_cutoff in scaling_factors.items():
        reduction_per_subspace[descriptor] = []
        scaling_unred = fits_per_cutoff[0][1]
        # Exclude the first entry, as it is the reference
        for i in range(1,len(fits_per_cutoff)):
            reduction_per_subspace[descriptor].append((fits_per_cutoff[i][0], fits_per_cutoff[i][1]/scaling_unred))
    
        reduction_per_subspace[descriptor] = np.transpose(reduction_per_subspace[descriptor])
    
    return reduction_per_subspace
    
def plot_reduction_factors(reduction_per_subspace):
    fig, ax = plt.subplots(1,1,figsize=(5.2,6))
    fits_per_cutoff = reduction_per_subspace["virt_BSE"]
    ax.scatter(fits_per_cutoff[0],fits_per_cutoff[1],       label="Number of orbitals")
    ax.scatter(fits_per_cutoff[0],fits_per_cutoff[1]**2,    label="Memory consumption")
    ax.scatter(fits_per_cutoff[0],fits_per_cutoff[1]**3,    label="Computational effort")
    ax.legend(fontsize="x-small")
    ax.set_xlabel("Cutoff (eV)")
    ax.set_ylabel("Reduction factor")
    ax.set_xmargin(0.05)
    ax.set_xticks(fits_per_cutoff[0])
    ax.set_yscale("log")
    ax.set_ymargin(0.05)
    #ax.yaxis.set_major_locator(plt.MultipleLocator(0.25))
    #ax.set_ylim(0,1)
    fig.savefig(rel_path("BSE_reduction_factors.png"),transparent=True)
    
def plot_length_convergence_scatter(dict_BSE,len_exc):
    for exciton_name in range(len_exc):
        fig = plt.figure(figsize=(16,9))
        ax = fig.add_subplot(111)
        data_per_cutoff = dict_BSE.data_midx["bse-full-new"].xs(exciton_name,level="Level").unstack("Cutoff")
        for cutoff, df in data_per_cutoff.items():
            ax.scatter(df.index, df.values, label=f"Ξ={cutoff[1]}")
        ax.legend()
        ax.set_title(f"Convergence of exciton {exciton_name}")
        fig.savefig(rel_path(f"Length_convergence_exciton_{exciton_name}.png"))
        
def plot_length_convergence_bunched(dict_BSE,len_exc, exponent_x_axis=1,errorbars=True):
    fig = plt.figure(figsize=(16,9))
    ax = fig.add_subplot(111)
    for exciton_name in range(len_exc):
        data_per_length = dict_BSE.data_midx["bse-full-new"].xs(exciton_name,level="Level").unstack("Length").transpose()
        y = data_per_length.mean(axis=1)
        if errorbars:
            y_lower = data_per_length.mean(axis=1) - data_per_length.min(axis=1)
            y_upper = data_per_length.max(axis=1) - data_per_length.mean(axis=1)
            yerr=[y_lower, y_upper]
        else:
            yerr = None
        ax.errorbar(np.float64(data_per_length.index.levels[1])**exponent_x_axis, y, 
                    yerr=yerr,
                    linewidth=3,
                    #fmt="none", capsize=5, elinewidth=2, marker="o", markersize=10,
                    #uplims=True, lolims=True,
                    label=f"{ordinal(exciton_name+1)} excitation level ")
        pass
    pass
    ax.legend(ncols=2)
    ax.set_ylim(1.7,4.5)
    #ax.set_title(f"Convergence of excitons")
    ax.set_xlabel(f"Length of Ribbon ")
    ax.set_ylabel("Excitation energy (eV)")
    ax.set_xticks(np.arange(1,11.01,step=2))
    
    # Create secondary x-axis
    ax2 = ax.secondary_xaxis('top', functions=(ribbons_to_atoms, atoms_to_ribbons))
    ax2.set_xlabel('Number of atoms')
    ax2.set_xticks(ribbons_to_atoms(np.arange(1,11.01,step=2)))
    
    fig.savefig(rel_path(f"Length_convergence_bunched_exponent_x={exponent_x_axis}.png"),transparent=True)

def plot_length_convergence_single(dict_BSE,len_exc, exponent_x_axis=1,cutoff=-1):
    fig = plt.figure(figsize=(10.07,6.2),dpi=400)
    ax = fig.add_subplot(111)
    for exciton_name in range(len_exc):
        data_per_length = dict_BSE.data_midx["bse-full-new"].xs(exciton_name,level="Level").unstack("Length").transpose()
        y = data_per_length.loc[:,cutoff]
        ax.plot(np.float64(data_per_length.index.levels[1])**exponent_x_axis, y, 
                    linewidth=3,
                    label=f"{ordinal(exciton_name+1)} excitation level ")
        pass
    pass
    ax.legend(ncols=2,fontsize="x-small")
    ax.set_ylim(1.7,4.5)
    #ax.set_title(f"Convergence of excitons")
    ax.set_xlabel(f"Length of nanographene L")
    ax.set_ylabel("Excitation energy (eV)")
    ax.set_xticks(np.arange(1,11.01,step=2))
    
    # Create secondary x-axis
    ax2 = ax.secondary_xaxis('top', functions=(ribbons_to_atoms, atoms_to_ribbons))
    ax2.set_xlabel('Number of atoms')
    ax2.set_xticks(ribbons_to_atoms(np.arange(1,11.01,step=2)))
    
    fig.savefig(rel_path(f"Length_convergence_cutoff={cutoff}_exponent_x={exponent_x_axis}.png"),transparent=True)

def ribbons_to_atoms(n_ribbons):
    return 18*n_ribbons+8

def atoms_to_ribbons(n_atoms):
    return (n_atoms-8)/18

def plot_length_convergence_cutoff(dict_BSE,len_exc):
    fig = plt.figure(figsize=(16,9))
    ax = fig.add_subplot(111)
    for exciton_name in range(len_exc):
        data_per_cutoff = dict_BSE.data_midx["bse-full-new"].xs(exciton_name,level="Level").unstack("Length").transpose()
        y = data_per_cutoff.mean(axis=1)
        y_lower = data_per_cutoff.min(axis=1).values
        y_upper = data_per_cutoff.max(axis=1).values
        ax.plot(data_per_cutoff.index.levels[1], y_upper-y_lower,
                    #fmt="none", capsize=5, elinewidth=2, marker="o", markersize=10,
                    #uplims=True, lolims=True,
                    label=f"Exciton {exciton_name}")
        pass
    pass
    multiples = {c:0 for c in data_per_cutoff.index.levels[1]}
    for cutoff in data_per_cutoff.columns:
        try:
            x_line = int(np.min(np.where(np.isnan(data_per_cutoff.loc[:,cutoff]))))
            multiples[x_line] += 1
            ax.axvline(x=x_line+0.05, color="black", linestyle="--")
            ax.text(x_line+0.05+0.02, 0.02+0.03*multiples[x_line], f"Ξ={cutoff}", rotation=90, verticalalignment="bottom")
        except ValueError as e:
            print(f"Could not find NaNs for cutoff {cutoff}")
        

    ax.legend()
    ax.set_title(f"Convergence of cutoff")
    ax.set_xlabel("Cutoff for unoccupied orbitals (eV)")
    ax.set_ylabel("Exciton Energy Difference (eV)")
    fig.savefig(rel_path(f"Length_convergence_cutoff.png"))
        
if __name__ == "__main__":
    indices_exc = list(range(8))
    dict_BSE_calc = BSE_ribbon_cutoffs(rel_path("."), ["bse-full-new", "timing","orbitals"], 
                                       #dir_prefix_excl="08",
                                       indices_exc=indices_exc,
                                        cutoffs=[10,20,40,60,80,-1], debug_flag=True)

    write_BSE_to_excel(dict_BSE_calc, rel_path("BSE_nanographenes.xlsx"), pivot=True)
    descriptors = ["virt_BSE", "occ_BSE", "virt_GW", "occ_GW"]
    for descr in descriptors:
        plot_scaling(dict_BSE_calc, descr)

    plot_reduction_factors(extract_reduction_factors(dict_BSE_calc))
    plot_length_convergence_scatter(dict_BSE_calc,len_exc=len(indices_exc))
    for expon in [1,-1,-2]:
        plot_length_convergence_bunched(dict_BSE_calc,len_exc=len(indices_exc),exponent_x_axis=expon, errorbars=True)
        plot_length_convergence_single(dict_BSE_calc,len_exc=len(indices_exc),exponent_x_axis=expon,cutoff=10)
        plot_length_convergence_cutoff(dict_BSE_calc,len_exc=len(indices_exc))
    