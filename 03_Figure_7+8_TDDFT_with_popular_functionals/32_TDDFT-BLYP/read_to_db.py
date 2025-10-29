import os
import sqlite3
import glob
from benchmark_utils import *
from utils.utils import *
from utils.database import create_tables, insert_vals_to_db

def main():
    root_directory = rel_path(".")  # Replace with your root directory path
    db_path = os.path.join(os.environ["DATABASES"], "nanographenes_tddft_new_hybs.db")  # Replace with your database path

    # Step 1: Clean the output files
    clean_output_files(root_directory)

    # Step 2: Set up database connection
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Step 3: Optionally, create or clear tables
    # Uncomment if you need to create or clear tables
    # try:
    #     create_tables(cursor, run_type="Nanographenes")
    # except sqlite3.OperationalError as e:
    #     print(e)
    #clear_tables(cursor)

    # Step 4: Traverse directories and insert data into the database
    for dirpath, dirnames, filenames in os.walk(root_directory):
        dir_name = os.path.basename(dirpath)
        if "nanographene" in dir_name and not "99" in dirpath:
            # Use your existing function to insert values into the database
            insert_vals_to_db(
                cursor=cursor,
                path=dirpath,
                run_type="Nanographenes",
                qchem_package='cp2k',
                num_exc_states=100,
                methods=['tddftpt'],
                state_spin='Singlet',
                basis_set=None,
                log_level=3,  # Adjust log level as needed
                use_most_recent=True
            )

    # Step 5: Commit changes and close the database connection
            conn.commit()
    conn.close()

if __name__ == "__main__":
    main()
