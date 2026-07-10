#!/usr/bin/env bash
set -euo pipefail

# Generate and submit GPUMD NPT equilibration jobs.
# Edit these lists for additional state points.
temperatures=(3000)
pressures=(15 20)

: "${MODEL_XYZ:?Set MODEL_XYZ to the input extxyz structure file.}"
: "${NEP_TXT:?Set NEP_TXT to the NEP potential file.}"

for T in "${temperatures[@]}"; do
  for P in "${pressures[@]}"; do
    folder="T${T}_P${P}"
    mkdir -p "${folder}"
    cp "${MODEL_XYZ}" "${folder}/model.xyz"
    cp "${NEP_TXT}" "${folder}/nep.txt"
    cp run_npt_template.in submit_gpumd.sh "${folder}/"
    sed -e "s/temperature/${T}/g" -e "s/pressure/${P}/g" \
      "${folder}/run_npt_template.in" > "${folder}/run.in"
    (
      cd "${folder}"
      sbatch submit_gpumd.sh
    )
  done
done

echo "NPT job folders were generated and submitted."
