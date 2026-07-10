import os
import re
from glob import glob
from itertools import product

from ase.data import atomic_masses, atomic_numbers
from ase.io import read, write


def generate_lammps_input(
    atoms,
    data_file,
    in_file,
    potential_file,
    st,
    et,
    sp,
    ep,
    steps,
):
    elements = sorted(
        set(atoms.get_chemical_symbols()),
        key=list(atoms.get_chemical_symbols()).index,
    )

    chem_type = " ".join(elements)
    mass_list = [
        atomic_masses[atomic_numbers[element]]
        for element in elements
    ]

    write(
        data_file,
        atoms,
        format="lammps-data",
        specorder=elements,
    )

    with open(data_file, "a") as f:
        f.write("\nMasses\n\n")
        for i, mass in enumerate(mass_list, start=1):
            f.write(f"{i} {mass:.5f}  # {elements[i-1]}\n")

    lmp = f"""boundary        p p p
units           metal
neigh_modify    delay 2 every 1
atom_style      atomic
box             tilt large
timestep        0.001

read_data       {os.path.basename(data_file)}

pair_style      nep
pair_coeff      * * {potential_file} {chem_type}

neighbor        2.0 bin
neigh_modify    every 1 delay 0 check yes

thermo          100
thermo_style    custom step lx ly lz press pxx pyy pzz ke pe

change_box      all triclinic

fix             1 all npt temp {st} {et} 0.1 aniso {sp} {ep} 0.1

dump            3 all custom 10000 dump_real.traj element xu yu zu
dump_modify     3 element {chem_type}

run             {steps}
"""

    with open(in_file, "w") as f:
        f.write(lmp)


def generate_master_submission_script(
    num_tasks,
    T,
    P,
    partition,
    node,
    ncore,
    usetime,
    jobname,
    script_name="submit_serial_tasks.sh",
):
    content = f"""#!/bin/bash
#SBATCH -N {node}
#SBATCH -n {ncore}
#SBATCH -p {partition}
#SBATCH -J {jobname}
#SBATCH -t {usetime}:00:00

LMP_EXEC="/home/gengzi/Jiangwj/bin/lammps/lammps-stable_29Aug2024_update1/src/lmp_mpi"

echo "Starting a single job to run {num_tasks} tasks serially."
echo "======================================================"

for TASK_ID in $(seq 1 {num_tasks})
do
    WORKDIR="POSCAR_${{TASK_ID}}/T{T}_P{P}"

    echo "Starting sub-task ${{TASK_ID}} in directory ${{WORKDIR}}"

    if [ -d "$WORKDIR" ]; then
        cd "$WORKDIR"

        mpirun $LMP_EXEC < in.lmp > out.lmp

        echo "Sub-task ${{TASK_ID}} finished."

        cd ../..
    else
        echo "Directory ${{WORKDIR}} not found. Skipping."
    fi

    echo "------------------------------------------------------"

done

echo "======================================================"
echo "All {num_tasks} tasks have been completed."
"""

    with open(script_name, "w") as f:
        f.write(content)

    os.chmod(script_name, 0o755)

    print(f"\nSubmission script generated: {script_name}")
    print(f"{num_tasks} calculations will be executed sequentially.")
    print(f"Submit the job using: sbatch {script_name}")


def setup_all_simulations(
    temp_list,
    press_list,
    steps=100000,
    partition="standard",
    node=1,
    ncore=40,
    usetime=120,
    potential_file="nep_C.txt",
):
    def sort_key(filename):
        match = re.search(r"POSCAR_(\d+).vasp", filename)
        return int(match.group(1)) if match else 0

    structure_files = sorted(
        glob("POSCAR_*.vasp"),
        key=sort_key,
    )

    if not structure_files:
        print("Error: No POSCAR_*.vasp files found.")
        return

    print(
        f"Found {len(structure_files)} structures."
    )

    for struct_file in structure_files:
        struct_name = os.path.splitext(
            os.path.basename(struct_file)
        )[0]

        atoms = read(struct_file)

        for T, P in product(temp_list, press_list):
            subdir = f"{struct_name}/T{T}_P{P}"
            os.makedirs(subdir, exist_ok=True)

            print(f"Creating {subdir}")

            generate_lammps_input(
                atoms=atoms,
                data_file=f"{subdir}/eq.dat",
                in_file=f"{subdir}/in.lmp",
                potential_file=potential_file,
                st=T,
                et=T,
                sp=P,
                ep=P,
                steps=steps,
            )

    if temp_list and press_list:
        generate_master_submission_script(
            num_tasks=len(structure_files),
            T=temp_list[0],
            P=press_list[0],
            partition=partition,
            node=node,
            ncore=ncore,
            usetime=usetime,
            jobname="LAMMPS_serial",
        )


if __name__ == "__main__":
    temp_range = [1000]
    press_range = [200000]

    if len(temp_range) > 1 or len(press_range) > 1:
        print(
            "Warning: the submission script uses only the first "
            "temperature and pressure values."
        )

    setup_all_simulations(
        temp_list=temp_range,
        press_list=press_range,
    )