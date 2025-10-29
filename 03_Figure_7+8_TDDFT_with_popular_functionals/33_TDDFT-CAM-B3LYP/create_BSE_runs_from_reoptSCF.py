import os
from Nanographenes.ribbon_utils import *
from Nanographenes.ribbon_main import *

# Define the main directory
dir_preoptSCF = '/scratch/hpc-prf-metdyn/eprop2d2_Max/02_BSE_on_Nanoribbons/11_Pipeline_RKS_GTH/24_SCF_for_TDDFT_aug-cc-pVDZ_admm-2'

files = ["TDDFT_pattern.inp", "run_pattern.slurm", "BASIS_augMOLOPT_GTH"]

num_max_ribbon_stripes = 13
num_min_ribbon_stripes = 1
dict_farming_addit = {
                            #"_BETA": [1],
                            "CUTOFF_RADIUS": ["X"]*1,
                            "BASIS_SET ORB": ["aug-DZVP-MOLOPT-GTH-tier-2"]*1,
                            #"BASIS_SET RI_AUX": ["aug-cc-pVDZ-RIFIT"]*3,
                            "BASIS_SET AUX_FIT": ["admm-2"]*1
    }
patterns_addit = dict()
info_addit = ""
#if True:
for i_addit in range(len(list(dict_farming_addit.values())[0])):
    patterns_addit = dict()
    info_addit = "" 
    for k, v in dict_farming_addit.items():
        info_addit += f"_{k}_{v[i_addit]}".replace(" ","-")
        patterns_addit[k] = f"{v[i_addit]}"
    farm_BSE(dir_preoptSCF, "Nanographene_*_red+geoopt.xyz", "BSE@geoopt", execute_slurm=True, 
                num_max_ribbon_stripes=num_max_ribbon_stripes, num_min_ribbon_stripes=num_min_ribbon_stripes,
                files=files, 
                info_addit=info_addit, i_addit=i_addit+100, patterns_addit=patterns_addit,
                gw_lev_occ_scale=None, gw_lev_virt_scale=None,
                pattern_wfn_subdir="_BETA_0.1_BASIS_SET-ORB_aug-cc-pVDZ_BASIS_SET-AUX_FIT_admm-2",
                skip_wfn=True
                )
#farm_BSE(dir_preoptSCF, "Nanographene_*_red+geoopt.xyz", "BSE@geoopt", False, num_max_ribbon_stripes, files)
