# Sourced by every internals job script: modules, conda env, and where big files go.
# Copy of slurm/env.sh (DJ, commit 8aa2337). Changes: the scratch path is Rach's, and
# PYTHONNOUSERSITE keeps ~/.local packages out of the env.
export VLMCTX_SCRATCH=/insomnia001/depts/edu/users/ryc2126/vlm_context
export VLMCTX_ENV=$VLMCTX_SCRATCH/envs/vlm
export HF_HOME=$VLMCTX_SCRATCH/hf            # model + dataset cache (not in home/git)
export PIP_CACHE_DIR=$VLMCTX_SCRATCH/pip-cache
export CONDA_PKGS_DIRS=$VLMCTX_SCRATCH/conda-pkgs   # shared anaconda cache is read-only
export PYTHONPATH="$SLURM_SUBMIT_DIR/src${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONUNBUFFERED=1
export PYTHONNOUSERSITE=1
export USE_HUB_KERNELS=NO   # transformers would fetch optional GPU kernels from the Hub; use built-in PyTorch ops
module load anaconda/2023.09
eval "$(conda shell.bash hook)"
if [ -d "$VLMCTX_ENV" ]; then conda activate "$VLMCTX_ENV"; fi
