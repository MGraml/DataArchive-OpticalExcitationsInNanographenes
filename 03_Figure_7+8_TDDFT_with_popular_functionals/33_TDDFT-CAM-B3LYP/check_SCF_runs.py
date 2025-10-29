import os
import shutil
import datetime
import subprocess
import glob
from utils.utils import assert_cp2k_success, rel_path, glob_unique


def process_subdirectories(base_dir, pattern):
    """
    Iterates through subdirectories matching a given pattern and performs the specified operations.
    """
    matched_dirs = glob.glob(os.path.join(base_dir, pattern+"*"))
    #
    #for dirs in os.listdir(base_dir):
        # Filter directories matching the pattern
        #matched_dirs = [d for d in dirs if pattern in os.path.basename(d)]
    for subdir in matched_dirs:
        subdir_path = subdir#os.path.join(root, subdir)

        # Find files matching "Out*out" in the subdirectory
        out_files = [f for f in os.listdir(subdir_path) if f.startswith("OUT") and f.endswith("out")]

        # Ensure only one Out*out file exists
        if len(out_files) > 1:
            print(f"Warning: Found {len(out_files)} 'Out*out' files in {subdir_path}. Skipping...")
            continue


        try:
            out_file_path = os.path.join(subdir_path, out_files[0])
            # Check if the file is fine using assert_cp2k_success
            assert_cp2k_success(out_file_path)
            continue
        except Exception as e:
            # Create a timestamped subdirectory for failed checks
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            failed_dir = os.path.join(subdir_path, f"TDDFT_failed_check_on_{timestamp}")
            os.makedirs(failed_dir, exist_ok=True)

            # Copy all files from the subdir to the new directory
            for file in os.listdir(subdir_path):
                full_file_path = os.path.join(subdir_path, file)
                if os.path.isfile(full_file_path):
                    shutil.copy2(full_file_path, failed_dir)

            # Remove files matching "OUT*" in the subdirectory
            out_files_to_remove = [f for f in os.listdir(subdir_path) if f.startswith("OUT")]
            for file in out_files_to_remove:
                os.remove(os.path.join(subdir_path, file))
                
                
            #Adapt SCF_preopt.inp file
            input_file_path = glob_unique(os.path.join(subdir_path,"TDDFT.inp"))
            with open(input_file_path, "r") as f:
                file_lines = f.readlines()
                
            # for i_line, line in enumerate(file_lines):
            #     if "WFN_RESTART_FILE_NAME" in line:
            #         file_lines[i_line] = "!" + line
                
            #     if "ELECTRONIC_TEMPERATURE [K] 500" in line:
            #         file_lines[i_line] = "  ELECTRONIC_TEMPERATURE [K] 1000\n"
                
            with open(input_file_path, "w") as f:
                f.writelines(file_lines)
                
            #Adapt run.slurm file
            run_slurm_path = glob_unique(os.path.join(subdir_path,"run.slurm"))
            with open(run_slurm_path, "r") as f:
                file = f.read()
                
            # file = file.replace("module load chem/CP2K/c0268df-foss-2023b-gcc-openmpi-openblas", 
            #                     "module load chem/CP2K/2025.1-foss-2023b-gcc-openmpi-openblas")
            # file = file.replace("local24","local25")
            # file = file.replace("largemem", "normal")
            #file = file.replace("--time=4:00:00", "--time=6:00:00")

            with open(run_slurm_path, "w") as f:
                f.write(file)

            # Change to the directory and execute "sbatch run.slurm"
            os.chdir(subdir_path)
            try:
                subprocess.run(["sbatch", "run.slurm"], check=True)
                print(f"Executed 'sbatch run.slurm' in {subdir_path}")
            except subprocess.CalledProcessError as e:
                print(f"Error executing 'sbatch run.slurm' in {subdir_path}: {e}")


if __name__ == "__main__":
    # Specify the base directory and pattern to match
    BASE_DIR = rel_path(".")  # Change this to your base directory
    PATTERN = "0"  # Replace with the pattern to match

    process_subdirectories(BASE_DIR, PATTERN)
