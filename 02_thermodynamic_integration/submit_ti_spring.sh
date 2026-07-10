#!/bin/sh
#SBATCH -p qgpu_3090
#SBATCH --gres=gpu:1
#SBATCH --mem=20G
#SBATCH --job-name=lrm_D
#nvidia-smi dm0on -d 30 -s um -o T > nvi_30.log&
module load CUDA/11.2.2
#conda activate kwfeng
/hpcfs/fhome/hjxiang-gpu/jiangweijian/bin/GPUMD-master/src/gpumd > gpu.out

