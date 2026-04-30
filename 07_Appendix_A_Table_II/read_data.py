import os
import pandas as pd


def _parse_directory_metadata(directory_name):
    parts = directory_name.split("_")
    if len(parts) < 4:
        return None, None, None

    functional = parts[-1]
    method = parts[1]
    molecule = "_".join(parts[2:-1])
    return molecule, functional, method

def extract_cp2k_data():
    results = []
    
    # Iterate through all items in the current directory
    for d in sorted(os.listdir('.')):
        # Check if it's a directory and starts with "0"
        if os.path.isdir(d) and d.startswith('0'):
            out_path = os.path.join(d, 'cp2k.out')
            
            # Skip if no output file exists yet
            if not os.path.exists(out_path):
                print(f"Skipping {d}: No cp2k.out found.")
                continue
            
            # Initialize our target variables as None
            exc_energy = None
            tddft_guess = None
            hl_gap = None

            molecule, functional, method = _parse_directory_metadata(d)
            
            in_tddft_guess_section = False
            tddft_results_section= False
            
            with open(out_path, 'r') as f:
                for line in f:
                    # 1. BSE / RPA Excitation Energy
                    # Looks for: BSE|      1        Singlet         -TDA-                       6.2443
                    if "BSE|" in line and "-TDA-" in line:
                        parts = line.split()
                        if len(parts) > 1 and parts[1] == "1":
                            exc_energy = parts[-1]
                            break  # We can stop after finding the first excitation energy
                    
                    # 2. TDDFT Excitation Energy
                    # Looks for: TDDFPT|      1       6.48145  ...
                    elif "TDDFPT run converged in" in line:
                        tddft_results_section = True
                    elif tddft_results_section and "TDDFPT|" in line:
                        parts = line.split()
                        if len(parts) > 2 and parts[1] == "1":
                            exc_energy = parts[2]
                            break  # We can stop after finding the first excitation energy
                            
                    # 3. TDDFT Initial Guess (First state)
                    # Detect the header, then grab the line starting with "1"
                    elif "TDDFPT Initial Guess" in line:
                        in_tddft_guess_section = True
                    elif in_tddft_guess_section:
                        parts = line.split()
                        # Looking for: 1               8                    9               5.64000
                        if len(parts) > 0 and parts[0] == "1":
                            tddft_guess = parts[-1]
                            in_tddft_guess_section = False # Turn off flag after catching state 1
                            
                    # 4. HOMO-LUMO Gap (GW-RPA, BSE)
                    # Looks for: HOMO-LUMO gap in evGW0 iteration  5 (eV)        11.1862
                    elif "HOMO-LUMO gap in" in line:
                        hl_gap = line.split()[-1]

            results.append({
                "Molecule": molecule if molecule else "N/A",
                "functional": functional if functional else "N/A",
                "exc_energy": float(exc_energy) if exc_energy else None,
                "gap": float(tddft_guess) if tddft_guess else (float(hl_gap) if hl_gap else None),
                "method": method if method else "N/A",
            })

    df = pd.DataFrame(results, columns=["Molecule", "functional", "exc_energy", "gap", "method"])

    long_df = df.melt(
        id_vars=["Molecule", "method", "functional"],
        value_vars=["gap", "exc_energy"],
        var_name="property",
        value_name="value",
    )

    summary_df = long_df.pivot_table(
        index=["property", "method"],
        columns=["Molecule", "functional"],
        values="value",
        aggfunc="first",
    )

    row_order = [
        ("gap", "TDDFT"),
        ("gap", "BSE"),
        ("gap", "GW-RPA"),
        ("exc_energy", "KS-RPA"),
        ("exc_energy", "GW-RPA"),
        ("exc_energy", "TDDFT"),
        ("exc_energy", "BSE"),
    ]
    summary_df = summary_df.reindex(
        pd.MultiIndex.from_tuples(row_order, names=["property", "method"])
    )

    molecule_priority = {"Ethene": 0, "Benzene": 1, "Nanographene_1": 2}
    functional_priority = {"PBE": 0, "PBE0": 1}
    ordered_columns = sorted(
        summary_df.columns,
        key=lambda col: (
            molecule_priority.get(col[0], 99),
            functional_priority.get(col[1], 99),
            col[0],
            col[1],
        ),
    )
    summary_df = summary_df[ordered_columns]

    formatted_df = summary_df.applymap(
        lambda x: f"{x:.2f}" if pd.notna(x) else ""
    )
    print(formatted_df)
    return summary_df

if __name__ == "__main__":
    extract_cp2k_data()