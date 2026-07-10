# Data and Code for Crystal Synthesizability Study

This repository contains input templates and scripts supporting the calculations reported in the manuscript "Crystal Synthesizability from the Potential Energy Landscape: A Diamond Case Study".

## Contents

- `01_NPT_equilibration/`: GPUMD input template and submission scripts for NPT equilibration calculations.
- `02_thermodynamic_integration/`: GPUMD input template and submission scripts for thermodynamic-integration calculations using the `ti_spring` method.
- `create_structure.py`: Python script for generating random 32-atom carbon structures in POSCAR format.
- `lammps_MD.py`: Python script for preparing LAMMPS NPT molecular-dynamics input files from POSCAR structures.

## Notes

The GPUMD and LAMMPS calculations require the corresponding executables and carbon NEP potential file. Paths to executables and potential files should be adjusted for the user's local computing environment.
