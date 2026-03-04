#!/bin/bash -l
# Job Name and Files (also --job-name)
#SBATCH -J 00303_GW-RPA_PBE0

#Output and error (also --output, --error):
#SBATCH --output=cp2k.out
#SBATCH --error=cp2k.err

#Mailing
#SBATCH --mail-user=maximilian.graml@ur.de
#SBATCH --mail-type=END,FAIL

#Initial working directory (also --chdir):
#SBATCH -D /scratch/hpc-prf-metdyn/eprop2d2_Max/02_BSE_on_Nanoribbons/11_Pipeline_RKS_GTH/41_Appendix_A_automatic_workflow/00303_GW-RPA_Nanographene_1_PBE0

# Change here the job size and time limit:
#SBATCH --time=0:30:00
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=4
#SBATCH -p normal
#SBATCH --exclusive
#SBATCH --account=hpc-prf-metdyn

#Setup of execution environment
#SBATCH --export=NONE
unset SLURM_EXPORT_ENV

module reset
####module load chem/Libint/2.6.0-GCC-12.2.0-lmax-7-cp2k
module load chem/CP2K/2025.2-foss-2025a-gcc-openmpi-openblas

export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
export OMP_PLACES=cores
export OMP_PROC_BIND=true
#ulimit -s unlimited
#export OMP_STACKSIZE=32g


srun --mpi=pmix_v3 cp2k.psmp *inp
