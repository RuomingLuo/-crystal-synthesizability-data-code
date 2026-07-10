#!/usr/bin/env bash
set -euo pipefail

# Generate and submit GPUMD thermodynamic-integration jobs.
# Folder names follow pressure_temperature, for example 15_3000.
temperatures=(3000)
pressures=(15)

: "${MODEL_XYZ:?Set MODEL_XYZ to the input extxyz structure file.}"
: "${NEP_TXT:?Set NEP_TXT to the NEP potential file.}"

for T in "${temperatures[@]}"; do
  for P in "${pressures[@]}"; do
    folder="${P}_${T}"
    mkdir -p "${folder}"
    cp "${MODEL_XYZ}" "${folder}/model.xyz"
    cp "${NEP_TXT}" "${folder}/nep.txt"
    cp run_ti_spring_template.in submit_ti_spring.sh "${folder}/"
    sed -e "s/temp 1000/temp ${T}/g" -e "s/press 0.0/press ${P}.0/g" \
      "${folder}/run_ti_spring_template.in" > "${folder}/run.in"
    (
      cd "${folder}"
      sbatch submit_ti_spring.sh
    )
  done
done

echo "Thermodynamic-integration job folders were generated and submitted."
