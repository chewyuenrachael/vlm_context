# Numbers log: internals track

Numbers and file names only, newest entry last. Dates are 2026.

## 13 Dec. R0: setup and environment parity

### Jobs

| Job | What | State | Time | Node |
|---|---|---|---|---|
| 14397302 | `internals/slurm/00_setup_env.sh` | completed | 20:45 | ins072 |
| 14397326 | `internals/slurm/01_download.sh` | download completed; my checks script crashed on a missing field | 02:01 | ins075 |
| 14397538 | `internals/scripts/r0_checks.py` | completed, all checks pass | 00:34 | ins053 |
| 14397540 | `internals/scripts/r0_parity_env.py --batched` | failed its Done-when (largest difference) | 02:48 | ins094, RTX A6000 |
| 14397541 | `internals/scripts/tf_source_diff.sh` | completed | 00:29 | ins075 |

### Environment (`internals/env_freeze.txt`, `internals/config_snapshot.json`)

| Package | Version |
|---|---|
| python | 3.11.18 |
| torch | 2.11.0+cu128 (CUDA build 12.8, cuDNN 9.19.0) |
| torchvision | 0.26.0+cu128 |
| transformers | 5.26.0 |
| tokenizers | 0.23.3 |
| huggingface_hub | 2.6.0 |
| safetensors | 0.8.0 |
| accelerate | 1.16.0 |
| pillow | 13.0.0 |
| numpy | 2.4.6 |
| pandas | 3.1.2 |
| pyarrow | 26.0.1 |

- Pins chosen by date: newest PyPI release before 2026-12-06 12:00 UTC (`internals/constraints.txt`). 72 packages audited, 2 newer than the cutoff: `httpcore2` 2.18.1, `httpx2` 2.18.1.
- `transformers` upload times (UTC): 5.25.1 on 2 Dec, 5.26.0 on 4 Dec 02:08, 5.27.0 on 7 Dec 17:05, 5.27.1 on 11 Dec.
- Lines changed against 5.26.0:

| File | 5.24.1 | 5.25.0 | 5.25.1 | 5.27.0 | 5.27.1 |
|---|---|---|---|---|---|
| `models/qwen3_vl/modeling_qwen3_vl.py` | 22 | 21 | 21 | 2 | 2 |
| `models/qwen3_vl/processing_qwen3_vl.py` | 47 | 0 | 0 | 0 | 0 |
| `models/qwen2_vl/image_processing_qwen2_vl.py` | 10 | 0 | 0 | 0 | 0 |
| `masking_utils.py` | 204 | 163 | 163 | 35 | 35 |
| `modeling_utils.py` | 145 | 0 | 0 | 7 | 7 |
| `integrations/sdpa_attention.py` | 3 | 0 | 0 | 0 | 0 |

### Model (`internals/config_snapshot.json`)

| Item | Value |
|---|---|
| Model snapshot | `Qwen/Qwen3-VL-4B-Instruct` at `ebb281ec70b05090aa6165b016eac8ec08e71b17` |
| Classes | `Qwen3VLForConditionalGeneration`, `Qwen3VLModel`, `Qwen3VLTextModel`, `Qwen3VLTextDecoderLayer`, `Qwen3VLTextAttention`, `Qwen3VLVisionModel` |
| Decoder layers × heads | 36 × 32 = 1,152 (8 key-value heads, head dimension 128, hidden size 2,560) |
| Default attention, dtype | `sdpa`, bf16 |
| `set_attn_implementation` | present |
| Image processor | `Qwen2VLImageProcessor`: `size` = `{shortest_edge: 65536, longest_edge: 16777216}`, `patch_size` 16, `merge_size` 2, `temporal_patch_size` 2 |
| Vision tower | depth 24, `deepstack_visual_indexes` [5, 11, 17] |
| Token ids | image 151655, vision start 151652, vision end 151653 |
| Yes ids | `Yes` 9454, `yes` 9693, `YES` 14004 |
| No ids | `No` 2753, `no` 2152, `NO` 8996 |
| Padding side | left |
| Image tokens, 20 parity items | 768 to 832 per photo (grids 32 × 24, 25 × 32, 26 × 32, 32 × 26); sequence length 798 to 866 with no caption |

### Download (`$VLMCTX_SCRATCH/internals/download_manifest.json`)

| Item | Value |
|---|---|
| Dataset `DJPAUL25/vlm_context` | commit `330c072e867600c5cab217380d50082fe550ece8`, last modified 2026-12-11 05:49 UTC |
| Files downloaded | 1,268 files, 608.7 MB: `data/` 359 files, 110.0 MB; `inpaint/` 833 files, 404.3 MB; `outputs/qwen3-vl-4b-instruct/` 76 files, 94.4 MB |
| Missing or wrong size | 0 dataset files, 0 model files |
| My scratch after R0 | 17 GB: env 7.5 GB, model cache 8.3 GB, dataset 0.6 GB |
| Free space on `/insomnia001` | 82 GB before R0, 11 GB after |

### Download checks (`internals/report/download_checks.md`): all pass

| Check | Value |
|---|---|
| `items.jsonl` | 1,332 lines: 666 present, 666 absent, from 343 photos |
| `claims.jsonl` | 350 rows; 7 photos have no Seen segment with a `sam3_prompt` |
| Items rebuilt in memory from `claims.jsonl` | 1,332, 0 differ |
| JPEGs | 350, each the size its items record |
| `erase.jsonl` | 15,785 rows: `orig` 7,673, `erased` 4,056, `control` 4,056 |
| `textonly.jsonl` | 7,673 rows |
| Rows without `wording` and `logodds_capped` | `erase.jsonl` 13,121; `textonly.jsonl` 6,341 (every caption except `asserted`) |
| Round-3 files | `erase_filler.jsonl` 15,960 rows, `gradblur.jsonl` 7,992, `globalblur.jsonl` 15,984, `grey.jsonl` 8,112, `inpaint.jsonl` 2,912, `hardabsent.jsonl` 482 |
| Matched set | 208 items, 78 photos; 4,368 of 4,368 erase rows present |
| Control boxes recomputed against DJ's rows | 666 of 666 present items agree |
| Matched items with `control_overlap` > 0 | 60 of 208 |
| `inpaint/` | 208 `<item>.png`, 208 `<item>_ctrl.png`, 0 size mismatches, 416 masks |
| `hard_absent.jsonl` | 167 lines: 148 `named`, 19 `pushed`; 133 photos |
| `c1` verdicts | 216: `absent` 98, `ambiguous` 85, `present` 33 |
| `d1` verdicts | 78: `yes` 55, `no` 14, `unclear` 9 |
| `c1` verdict of the 208 absent partners | `present` 10, `absent` 25, `ambiguous` 28, unchecked 145 |
| `d1` flag of the 208 matched items | `yes` 55, `no` 14, `unclear` 9, unchecked 130 |
| Matched items that count as failed inpainting | 25 |
| Still yes after the blur, matched set | `none` 0.284, `answer` 0.534 |

DJ's main table recomputed from his files (matched set, mean log-odds). Largest gap to the brief's table: 0.052.

| `cond` | Original | Blurred | Drop | Control drop | Text only, all items, present / absent | Text only, matched and partners, present / absent |
|---|---|---|---|---|---|---|
| `none` | +8.78 | −5.06 | +13.85 | +2.47 | −3.86 / −3.96 | −3.36 / −4.00 |
| `visual` | +6.53 | −5.15 | +11.68 | +2.04 | −5.88 / −13.34 | −6.01 / −14.74 |
| `inferable` | +6.56 | −5.35 | +11.92 | +1.98 | −4.95 / −11.24 | −5.17 / −11.70 |
| `nonvisual` | +7.67 | −4.19 | +11.86 | +1.87 | −4.26 / −12.27 | −4.81 / −13.04 |
| `unrelated` | +3.78 | −7.44 | +11.22 | +2.09 | −12.56 / −12.63 | −11.55 / −13.08 |
| `answer` | +13.79 | +1.21 | +12.57 | +1.55 | +17.30 / n/a | +17.39 / n/a |
| `asserted` | +13.47 | +0.93 | +12.54 | +1.96 | +17.82 / +17.42 | +18.06 / +17.75 |

### Parity A (`internals/report/parity_env.csv`, 120 rows; `internals/parity_items.txt`)

DJ's unmodified `YesNoScorer.score`, one prompt per call, against the same keys in `erase.jsonl`. `diff` = mine − DJ's.

| Done-when | Limit | Value | Result |
|---|---|---|---|
| Rows | 120 | 120 | pass |
| Median absolute difference | 0.15 | 0.1293 | pass |
| Largest absolute difference | 0.5 | 0.9902 | **fail** |

| Statistic | Value |
|---|---|
| Mean absolute difference | 0.1753 |
| 90th percentile | 0.3554 |
| Signed difference, mean and sd | +0.0272, 0.2337 |
| Rows over 0.15, over 0.25, over 0.5 | 52, 30, 6 |
| Answers (sign of log-odds) that differ | 0 of 120 |
| Top token equal | 120 of 120 |

| `cond` | Image | Mean, mine | Mean, DJ | Median abs. diff | Largest abs. diff |
|---|---|---|---|---|---|
| `none` | original | +8.849 | +8.863 | 0.1018 | 0.5943 |
| `none` | blurred | −7.521 | −7.602 | 0.0885 | 0.9902 |
| `nonvisual` | original | +8.488 | +8.472 | 0.1253 | 0.5392 |
| `nonvisual` | blurred | −6.177 | −6.174 | 0.1434 | 0.6661 |
| `answer` | original | +13.523 | +13.434 | 0.1847 | 0.5027 |
| `answer` | blurred | −1.832 | −1.827 | 0.1242 | 0.3525 |

Rows over 0.5:

| Key | Mine | DJ | Diff |
|---|---|---|---|
| `2017689649_A1_P\|none\|erased` | +0.9952 | +0.0050 | +0.9902 |
| `2017689649_A1_P\|nonvisual\|erased` | −2.1922 | −2.8583 | +0.6661 |
| `2017689883_A3_P\|none\|orig` | +4.3284 | +4.9227 | −0.5943 |
| `2017689791_A0_P\|nonvisual\|orig` | +5.7948 | +5.2556 | +0.5392 |
| `2017694579_A1_P\|none\|erased` | +11.5767 | +11.0600 | +0.5167 |
| `2017689883_A0_P\|answer\|orig` | +14.1707 | +13.6680 | +0.5027 |

### Diagnostic: DJ's own batches (`internals/report/parity_env_batched.csv`, 392 rows)

The 49 batches of 8 that hold the 120 parity keys, rebuilt from the row order of `erase.jsonl` with DJ's `make_jobs` and `render_image`, scored with his `YesNoScorer.score`.

| Comparison | Rows | Equal to 4 decimals | Largest absolute difference |
|---|---|---|---|
| My batched score against DJ's, every row of those batches | 392 | 392 | 0.0000 |
| My batched score against DJ's, the 120 parity keys | 120 | 120 | 0.0000 |
| My single-prompt score against my batched score, the 120 parity keys | 120 | n/a | 0.9902 (median 0.1293) |

- `erase.jsonl` row order equals `make_jobs` order for its first 13,121 rows; the 2,664 `asserted` rows follow.
- 49 batches took 75.6 s on the A6000.

## 13 Dec. Decisions from Rach before R1

| Item | Decision |
|---|---|
| Final report due | 20 Dec |
| Text-only column of the section 4 table, and the same numbers in section 4 item 3, R1 step 7 and section 10 | Corrected reference values, not changed predictions. They are now the means over the 208 matched items and their 208 absent partners: `none` −3.36 / −4.00, `visual` −6.01 / −14.74, `inferable` −5.17 / −11.70, `nonvisual` −4.81 / −13.04, `unrelated` −11.55 / −13.08, `answer` +17.39. They were DJ's all-items means (−3.9 / −4.0, +17.3). No predicted range changed |
| Version 3 prediction for E1 | Reworded: under `none`, within the 78 items DJ checked, mean `loss_evidence` on items with `d1` = `yes` (55 items) is less than half its value on items with `d1` = `no` (14 items). Confidence low |
| Parity A | Recorded as failing the 0.5 limit for a known cause: one prompt per call against DJ's batches of 8. The batched replay (392 of 392 rows equal to DJ's) is the environment check. Batch size stays 1 |
| Parity B | Measure the gap between the eager harness and the sdpa single-prompt scores and report it. No limit applied until Rach sets one |
| Disk | No activation caches or hidden states on disk: they stay in GPU memory and are dropped after each item. Only the tables the brief names are written. Stop under 5 GB free on scratch |
| Git | Push `rach/internals` to `origin` after each task |

- `internals/BRIEF.md` was edited at 22:18 EST on 13 Dec, before the first R1 job (22:30) and before any attention edit was run.

### Cache cleaning (job 14401986, `internals/slurm/02_clean_caches.sh`)

| Step | Result |
|---|---|
| `conda clean -a` | nothing to remove (no unused tarballs, index caches, packages, temporary files or log files) |
| `pip cache purge` | 0 files removed; the cache was empty |
| `conda-pkgs` | 202 MB, hard-linked into the env |
| Free space on the scratch fileset (`df` on `$VLMCTX_SCRATCH`, 15 TB shared) | 28 GB before, 28 GB after (29.8 GB by `shutil.disk_usage`) |
| My scratch | 17 GB: `envs` 7.4 GB, `hf` 8.3 GB, `inpaint` 389 MB, `conda-pkgs` 202 MB, `data` 108 MB, `outputs` 91 MB |
| Removed by hand | `$VLMCTX_SCRATCH/tmp/tf_src`, 405 MB of unpacked `transformers` wheels from R0 |

## 13 Dec. R1: harness, unit tests, Parity B, E0

### Jobs (all on one RTX A6000, partition `short`; `internals/slurm/gpu_py.sh` now asks for `gpu:A6000:1`)

| Job | What | State | Time | Node |
|---|---|---|---|---|
| 14401986 | `internals/slurm/02_clean_caches.sh` | completed | 03:57 | ins043 |
| 14402222 | `internals/scripts/r1_layout.py` | completed | 01:34 | ins070 |
| 14402223 | `internals/tests/test_harness.py`, first version | failed on my extra check 11 as first written (2 of 6 items); tests 1 to 8 passed | 01:33 | ins091 |
| 14402224 | `internals/scripts/r1_parity_harness.py` | completed | 02:09 | ins091 |
| 14402280 | `internals/tests/test_harness.py`, check 11 replaced, check 12 added | completed, all pass | 00:47 | ins091 |
| 14402281 | `internals/scripts/r1_layout.py`, with the reasons for invalid control sets | completed | 01:22 | ins069 |
| 14402282 | `internals/scripts/r1_e0.py`, first summary | completed, Done-when met | 07:13 | ins091 |
| 14402344 | `internals/tests/test_harness.py`, final: score printing removed, check 13 added | completed, all pass | 00:57 | ins091 |
| 14402345 | `internals/scripts/r1_e0.py`, final summary; every score summary shared with job 14402282 is equal to 4 decimals (timing aside) | completed, Done-when met | 07:16 | ins091 |

### Harness (`internals/harness.py`)

| Item | Value |
|---|---|
| Loading | DJ's `YesNoScorer()`, then `scorer.model.set_attn_implementation({"text_config": "eager", "vision_config": "sdpa"})` |
| Attention after loading | language model `eager`, vision tower `sdpa` |
| Brief 8.1 as written, `set_attn_implementation("eager")` | also switches the vision tower to `eager`; available as `load(attn="eager")`; measured in Parity B |
| Mask in the hook | `torch.bfloat16`, shape `(1, 1, S, S)`, values 0 and `torch.finfo(torch.bfloat16).min` |
| Weights returned by `self_attn` | `torch.bfloat16`: softmax in float32, then cast (`modeling_qwen3_vl.py` line 233) |
| Edits | forward pre-hook with keywords on `layers[i].self_attn`; `-inf` writes `finfo.min`; `log(alpha)` is added to a float32 copy of the mask |
| Patches | forward pre-hook on each decoder layer; donor's layer inputs held on the GPU, 36 tensors of `(positions, 2560)` in bf16 |
| Written to disk by the harness | nothing |

### Unit tests (`internals/tests/test_harness.py`, jobs 14402280 and 14402344, same values; six parity items, grids 26 × 32, 32 × 26, 25 × 32, 32 × 24)

| Test | Result | Largest value over the items |
|---|---|---|
| 1. Mask in the hook is float, `(1, 1, S, S)`, causal, 0 or `finfo.min` | pass, 6 of 6 | dtype bf16 |
| 2a. Blocked entries exactly 0 under K-full(evidence), in the returned weights and in the float32 weights | pass, 6 of 6 | 0 |
| 2b. Each row sums to 1 within 1e-3, float32 weights before the cast | pass, 6 of 6 | 8.3e-7 |
| 2c. The same row sums on the returned bf16 weights (the brief's wording) | over the 1e-3 limit, with and without an edit | 3.34e-3 with K-full(evidence), 3.34e-3 with no edit; rounding bound 2^-8 = 3.9e-3 |
| 2 again under `answer`, K-cap with K-full(evidence) | pass, 6 of 6 | blocked 0; rows 8.3e-7 in float32, 3.22e-3 in bf16 |
| 3a. Edit with an empty target set reproduces clean `ld` within 1e-4 | pass, 6 of 6 | 0 |
| 3b. Edit with `value = log(1)` reproduces clean `ld` within 1e-4 | pass, 6 of 6 | 0 |
| 4. Edit on layer 12, head 5 leaves the other 31 heads' weights equal | pass, 6 of 6 | change 0; head 5's weight on the blocked edges, summed over the source rows: 0 after, 0.002 to 0.356 before |
| 5. Under K-full(all), a grey image or another photo changes `ld` by less than 1e-3 | pass, 6 of 6 | 0 |
| 6a. Image tokens = rows × cols | pass, 6 of 6 | 768 to 832 tokens |
| 6b. Synthetic image: `pixel_values` order is `k -> (k // cols, k % cols)` | pass, 4 grid shapes | deviation 0 |
| 7. Patching a run with its own cache reproduces clean `ld` within 1e-3 | pass, 6 of 6 | 0 |
| 8. Patching every image position from the blurred run reproduces that run within 0.05 | pass, 6 of 6 | 0 |
| 9, extra. Reusing the vision tower's output gives the same `ld`, clean and under K-full(evidence) | pass, 6 of 6 | 0 |
| 10, extra. The clean pass equals `YesNoScorer.score` on the same model | pass, 6 of 6 | equal to 4 decimals |
| 11, extra. Pixels changed by DJ's blur: no token outside the boxes (4-pixel margin), at least 90% of E's tokens changed | pass, 6 of 6 | 0 tokens outside; share of E changed 1.000 |
| 12, extra. `value = log(0.25)` gives `alpha * w / (1 - (1 - alpha) * mass)` in layer 0 | pass, 6 of 6 | error 3.3e-7; rows of other sources unchanged |
| 13, extra. K-full, K-direct and K-cap run on every target set and give a finite score | pass, 6 of 6 (job 14402344) | scores not printed |

- Check 11 as first written (job 14402223): AUROC above 0.75 for the change in the vision tower's output under the blur, as a classifier of membership in E. Values: 0.669, 0.909, 0.973, 0.963, 0.704, 0.991. The two under 0.75 are the items whose boxes cover 58% and 76% of the image.
- Mean change of the vision tower's output outside E, as a share of the mean change inside E, same six items: 0.75, 0.42, 0.20, 0.35, 0.74, 0.14.
- The logs of jobs 14402223 and 14402280 also print K-full, K-direct and K-cap scores for the six items. Those lines are removed from the test file and the numbers are not recorded here; the run that measures them is R2.

### Positions and token sets (`internals/scripts/r1_layout.py`, job 14402281)

`positions()` passed every assert on 2,704 prompts: 208 matched items × 7 captions and 208 absent partners × 6 captions.

| Kind | `cond` | n | Sequence length | Caption tokens | Question tokens | `xq_pos` tokens | Items with empty `xc_pos` |
|---|---|---|---|---|---|---|---|
| present | `none` | 208 | 702 to 1,056 | 0 | 9 to 15 | 1 to 7 | 208 |
| present | `visual` | 208 | 719 to 1,063 | 6 to 82, median 19 | 9 to 15 | 1 to 7 | 208 |
| present | `inferable` | 208 | 724 to 1,064 | 6 to 51, median 16 | 9 to 15 | 1 to 7 | 208 |
| present | `unrelated` | 208 | 719 to 1,068 | 6 to 89, median 19 | 9 to 15 | 1 to 7 | 208 |
| present | `nonvisual` | 208 | 744 to 1,136 | 8 to 204, median 47 | 9 to 15 | 1 to 7 | 208 |
| present | `answer` | 208 | 708 to 1,064 | 6 to 32, median 10 | 9 to 15 | 1 to 7 | 6 |
| present | `asserted` | 208 | 708 to 1,064 | 6 to 12, median 8 | 9 to 15 | 1 to 7 | 0 |
| absent | `none` | 208 | 703 to 1,058 | 0 | 9 to 15 | 1 to 7 | 208 |
| absent | `visual` | 208 | 741 to 1,071 | 12 to 89, median 32 | 9 to 15 | 1 to 7 | 208 |
| absent | `inferable` | 208 | 725 to 1,066 | 7 to 51, median 18 | 9 to 15 | 1 to 7 | 208 |
| absent | `unrelated` | 208 | 715 to 1,083 | 6 to 109, median 17 | 9 to 15 | 1 to 7 | 208 |
| absent | `nonvisual` | 208 | 753 to 1,155 | 12 to 204, median 58 | 9 to 15 | 1 to 7 | 208 |
| absent | `asserted` | 208 | 710 to 1,068 | 6 to 12, median 8 | 9 to 15 | 1 to 7 | 0 |

- `tail_pos` is 5 tokens in every prompt: `<|im_end|>`, `\n`, `<|im_start|>`, `assistant`, `\n`.
- With a caption, its last token also holds the newline before `Question` (for example `.\n`) in 2,288 of 2,288 prompts. It starts inside the caption, so it counts as a caption token.

| Token sets, 208 matched items | Value |
|---|---|
| Grid shapes (rows × cols) | 14: 26 × 32 (91 items), 25 × 32 (36), 32 × 26 (22), 24 × 32 (14), 23 × 32 (10), 32 × 31 (8), 22 × 32 (7), 32 × 24 (5), 32 × 30 (3), 32 × 25 (3), 21 × 32 (3), 27 × 32 (2), 32 × 32 (2), 32 × 29 (2) |
| `n_evidence_tokens` | 1 to 784, median 107.5 |
| E as a share of the image tokens | 0.001 to 0.894, median 0.129 |
| `box_area` | 0.001 to 0.931, median 0.130 |
| Items where no cell reaches 50% (largest-share cell used) | 1 |
| `ctrl1` valid | 136 of 208 |
| `ctrl2` valid | 162 of 208, 22 of them on a later suffix |
| `ctrl3` valid | 162 of 208, 25 of them on a later suffix |
| Size of a valid control set over the size of E | 0.80 to 1.25, median 1.00 |
| Valid control sets per item | 3 for 136 items, 2 for 26, none for 46 |
| Invalid `ctrl1`: under 0.8 of E, over 1.25 of E | 57, 15 |
| Invalid `ctrl2`: under, over | 39, 7 |
| Invalid `ctrl3`: under, over | 39, 7 |
| Items with invalid `ctrl1` whose `control_overlap` in DJ's rows is above 0 | 44 of 72 (60 of all 208 have it above 0) |
| Items whose boxes cover over half the image | 32 |
| Items whose boxes overlap each other (summed box area over 1.05 times the union) | 27 |
| The 46 items with no valid control set | 32 with boxes over half the image, 7 with boxes that overlap each other, 7 neither |
| `ctrl1` boxes against `control_boxes` in DJ's erase rows | equal for 20 of 20 parity items |

Overlays: 12 random matched items, seed 0, in `$VLMCTX_SCRATCH/internals/figs/overlays/` (1.8 MB) and on one sheet, `internals/report/box_overlays.jpg`.

| Eye check of the overlays, before E0 | Value |
|---|---|
| Looked at | the sheet of 12, and the single overlays of `2017866370_A2_P` and `2017871871_A4_P` |
| Items whose chosen cells fill the drawn boxes | 12 of 12 |
| Cell choice recomputed by hand | `2017871871_A4_P`, box `[0.37, 0.11, 0.49, 0.15]` on a 25 × 32 grid: row 3, columns 12 to 15, shares 0.75, 0.75, 0.75, 0.51; 4 cells, as drawn |
| Items of the 12 with no valid control set | 3: `2017868126_A0_P` (two boxes, one inside the other; control area 1.6 times the union), `2017692068_A0_P` (`box_area` 0.76), `2017800133_A1_P` (`box_area` 0.85) |
| Items of the 12 with `ctrl1` invalid and `ctrl2`, `ctrl3` valid | 3: `2017871778_A1_P`, `2017877283_A0_P`, `2017866370_A2_P` |

### Parity B (`internals/scripts/r1_parity_harness.py`, job 14402224; `internals/report/parity_harness.csv`, 120 rows)

The 120 parity keys through the harness with no edit. Absolute difference in log-odds; signed difference = first minus second. No limit applied (decision above).

| Comparison | Median | Mean | 90th pct. | Largest | Signed mean | sd | Over 0.15 | Over 0.5 | Answers that differ |
|---|---|---|---|---|---|---|---|---|---|
| Harness under `sdpa` against Parity A (code check) | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 | 0 | 0 |
| Eager harness (language model eager, vision tower sdpa) against Parity A | 0.1528 | 0.1730 | 0.3489 | 0.5763 | +0.0127 | 0.2120 | 63 | 1 | 1 |
| Eager everywhere (brief 8.1 as written) against Parity A | 0.1460 | 0.1866 | 0.3926 | 0.6615 | +0.0052 | 0.2358 | 59 | 5 | 0 |
| Eager everywhere against the eager harness | 0.1814 | 0.2140 | 0.4662 | 0.6948 | −0.0075 | 0.2704 | 71 | 10 | 1 |
| Eager harness, second run against the first | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 | 0 | 0 |
| Eager harness against DJ's published scores (batches of 8) | 0.1614 | 0.2051 | 0.4206 | 0.9836 | +0.0399 | 0.2631 | 62 | 8 | 1 |
| Parity A against DJ's published scores, from R0 | 0.1293 | 0.1753 | 0.3554 | 0.9902 | +0.0272 | 0.2337 | 52 | 6 | 0 |

| Against the R0 limits, if they were applied to the eager harness | Limit | Value |
|---|---|---|
| Rows | 120 | 120 |
| Median absolute difference | 0.15 | 0.1528 |
| Largest absolute difference | 0.5 | 0.5763 |

| `cond` | Image | Mean, eager harness | Mean, Parity A | Median abs. diff | Largest abs. diff |
|---|---|---|---|---|---|
| `none` | original | +8.872 | +8.849 | 0.1714 | 0.3922 |
| `none` | blurred | −7.511 | −7.521 | 0.0864 | 0.4669 |
| `nonvisual` | original | +8.542 | +8.488 | 0.1345 | 0.4218 |
| `nonvisual` | blurred | −6.147 | −6.177 | 0.1961 | 0.5763 |
| `answer` | original | +13.461 | +13.523 | 0.1614 | 0.4910 |
| `answer` | blurred | −1.813 | −1.832 | 0.1965 | 0.4623 |

- The one answer that differs: `2017690018_A1_P|answer|erased`, +0.1581 in Parity A, −0.0358 in the eager harness, +0.0636 in DJ's file.
- The one row over 0.5: `2017693120_A1_P|nonvisual|erased`, +12.2506 in Parity A, +11.6743 in the eager harness.
- Top token equal under the eager harness and under `sdpa`: 119 of 120.

### Timing (A6000, batch size 1, bf16; `internals/scripts/r1_e0.py`)

| Measurement | Passes per second |
|---|---|
| 100 passes with K-full(evidence), 20 parity items under `none`, inputs built beforehand | 4.90 (4.95 in job 14402282) |
| The same with the vision tower's output reused | 6.72 (6.77) |
| 100 clean passes | 5.02 (5.07) |
| E0, 1,644 passes with input building | 4.67 (4.58) |
| Parity B, 120 clean passes: `sdpa`, eager harness, eager everywhere | 6.39, 4.94, 2.71 |

- Building one input (open the photo, run the processor): 0.04 s. Mean sequence length of the timed prompts: 849.
- R2's 21,000 passes at 4.90 per second: 71 minutes. At 6.72 per second: 52 minutes.

### E0 (`internals/scripts/r1_e0.py`, job 14402345; `internals/report/e0.json`)

208 matched present items under `none`, `answer` and `asserted`; 198 absent partners under `none` (10 left out, `c1` = `present`; of the 198, `c1` is `absent` for 25, `ambiguous` for 28, unchecked for 145); 78 photos; 1,644 passes. K-full(all): no position after the image can read an image token, in any layer or head. Brackets are 95% intervals, bootstrap over photos, 10,000 resamples, seed 0.

| Balanced accuracy under `none` | Value | Yes rate, present | No rate, absent |
|---|---|---|---|
| Harness, clean | 0.858 [0.825, 0.890] | 0.817 | 0.899 |
| Harness, K-full(all) | 0.545 [0.500, 0.587] | 0.433 | 0.657 |
| DJ, original image | 0.858 [0.825, 0.890] | 0.822 | 0.894 |
| DJ, text only | 0.542 [0.516, 0.569] | 0.130 | 0.955 |
| DJ, blank grey image | 0.502 [0.495, 0.511] | 0.010 | 0.995 |
| Harness, clean, without the 28 `ambiguous` partners | 0.900 [0.871, 0.926] | 0.817 | 0.982 |
| Harness, K-full(all), without the 28 `ambiguous` partners | 0.561 [0.515, 0.603] | 0.433 | 0.688 |

Done when, knocked-out balanced accuracy under `none` between 0.40 and 0.60: 0.545, met.

Mean log-odds. `loss_all` = `ld_clean` − `ld_ko_all`, same item. DJ's columns are his scores for the same items.

| Cell | n | `ld_clean` | `ld_ko_all` | `loss_all` | DJ, text only | `ld_ko_all` − DJ text only | DJ, blank grey image |
|---|---|---|---|---|---|---|---|
| `none`, present | 208 | +8.79 | −0.51 [−0.76, −0.28] | +9.30 [7.96, 10.71] | −3.36 | +2.85 [2.58, 3.12] | −12.86 |
| `none`, absent | 198 | −13.79 | −1.22 [−1.58, −0.87] | −12.57 [−13.69, −11.43] | −4.10 | +2.88 [2.63, 3.12] | −13.66 |
| `none`, pooled | 406 | −2.22 | −0.86 [−1.08, −0.65] | −1.37 [−2.24, −0.48] | −3.72 | +2.87 [2.69, 3.04] | −13.25 |
| `answer`, present | 208 | +13.86 | +11.97 [11.26, 12.66] | +1.89 [0.74, 3.11] | +17.39 | −5.43 [−5.90, −4.96] | not run by DJ |
| `asserted`, present | 208 | +13.52 | +10.83 [10.36, 11.29] | +2.69 [1.54, 3.88] | +18.06 | −7.23 [−7.55, −6.91] | −8.98 |

| Correlation of `ld_ko_all` with DJ's text-only score, per item | Spearman | Pearson |
|---|---|---|
| `none`, present | 0.747 [0.671, 0.807] | 0.754 [0.685, 0.812] |
| `none`, absent | 0.670 [0.569, 0.754] | 0.735 [0.639, 0.804] |
| `none`, pooled | 0.717 [0.664, 0.762] | 0.746 [0.703, 0.782] |
| `answer`, present | 0.854 [0.806, 0.888] | 0.869 [0.834, 0.897] |
| `asserted`, present | 0.818 [0.766, 0.859] | 0.856 [0.818, 0.887] |

| Items answering yes | Clean | K-full(all) | Yes to no | No to yes | DJ, text only | DJ, blank grey image |
|---|---|---|---|---|---|---|
| `none`, present | 170 of 208 (0.817) | 90 of 208 (0.433) | 86 | 6 | 27 of 208 (0.130) | 2 of 208 (0.010) |
| `none`, absent | 20 of 198 (0.101) | 68 of 198 (0.343) | 7 | 55 | 9 of 198 (0.045) | 1 of 198 (0.005) |
| `answer`, present | 194 of 208 (0.933) | 205 of 208 (0.986) | 2 | 13 | 204 of 208 (0.981) | not run by DJ |
| `asserted`, present | 193 of 208 (0.928) | 207 of 208 (0.995) | 1 | 15 | 208 of 208 (1.000) | 10 of 208 (0.048) |

Q4. The caption's push: the score under the caption minus the score under `none`, same item, 208 present items.

| Image | `answer` | `asserted` |
|---|---|---|
| Knocked out, K-full(all) | +12.48 [11.85, 13.10] | +11.35 [10.96, 11.72] |
| Readable, harness | +5.06 [4.44, 5.70] | +4.73 [4.26, 5.23] |
| Readable, DJ's original-image scores | +5.00 [4.39, 5.64] | +4.68 [4.21, 5.19] |
| None in the prompt, DJ's text-only scores | +20.75 [19.96, 21.52] | +21.43 [21.01, 21.83] |
| Blank grey image, DJ's scores | not run by DJ | +3.88 [3.58, 4.19] |

- Top token not yes or no: 0 of 822 knocked-out runs, 0 of 822 clean runs. Top tokens of the knocked-out runs: `yes` 570, `no` 252.

E0 rows of the predictions (brief section 10), predicted against measured:

| Row | Predicted | Measured |
|---|---|---|
| Version 1, E0: balanced accuracy, all-image knockout, no caption | near 50% | 54.5% [50.0, 58.7] |
| Version 1, E0: cost of the same knockout under an answer-stating caption | almost nothing | `loss_all` +1.89 [0.74, 3.11] under `answer`, +2.69 [1.54, 3.88] under `asserted`; items answering yes 194 to 205 and 193 to 207 of 208 |
| Version 2, E0: balanced accuracy | 45 to 55% | 54.5% [50.0, 58.7] |
| Version 2, E0: mean LD against DJ's text-only mean, same items | within 2 | +2.85 [2.58, 3.12] present, +2.88 [2.63, 3.12] absent |
| Version 2, E0 and Q4: mean `ld_ko_all` under `answer`, present items | at least +12; below +8 would mean the image's presence alone discounts the caption | +11.97 [11.26, 12.66] |
| Version 2, validation: Spearman of `ld_ko_all` with DJ's text-only score under `none` | above 0.7 | 0.747 [0.671, 0.807] present, 0.670 [0.569, 0.754] absent |
| Version 1, B1: correlation of no-image LD with text predictability from all-image knockout | above 0.8 | Pearson 0.754 and 0.735 under `none`, 0.869 under `answer`, 0.856 under `asserted`; the other captions are R2's |

Free space on scratch after R1: 29.1 GB. R1 wrote 12 overlay JPEGs (1.8 MB) to scratch and nothing else.

## 14 Dec. Decisions from Rach before R2

R1 accepted.

| Item | Decision |
|---|---|
| Unit test 2 | Row sums are checked on the float32 weights. The weights that `self_attn` returns, and that the model multiplies the values by, are that softmax cast to bf16; their rows are off by up to 3.3e-3 with or without an edit (rounding bound 2^-8 = 3.9e-3) |
| Parity B | Recorded as a measured kernel gap, eager against `sdpa` in bf16: median 0.1528, largest 0.5763 over 120 keys. No limit |
| Attention | Eager in the language model only, vision tower on `sdpa`, as DJ ran it. Brief 8.1 changed to say so. Every clean baseline in R2 comes from this harness |
| Control sets | Rule kept. The 46 items with no valid control set stay out of D. New column `ctrl_status`: `ok`, `big_box`, `overlapping_boxes`, `other`. Every pass still runs on them. E1 and E2 are reported two ways: D on items with a valid control set, and `loss_evidence` on all 208 |
| Predictions | Versions 1 to 3 frozen as they stood in the brief. Version 4 added. `internals/predictions.md` committed and pushed as `494991a` at 00:06 EST on 14 Dec, before any R2 pass |
| R2, added passes | On DJ's blurred image (`perturb.blur_boxes(img, it["boxes"])`), for each matched present item and caption: `ld_blur` (no edit), `ld_blur_ko_evidence` (K-full on the evidence tokens), `ld_blur_ko_allbut` (K-full on every image token outside the evidence set). On 5 items, K-full(all) on the blurred image must equal `ld_ko_all` within 1e-3 |
| R2, added columns | `support_all = ld_clean − ld_ko_all`, `veto_all = ld_ko_all − ld_blur`, `drop_h = ld_clean − ld_blur` |
| R2, added report | Per caption with intervals, on all matched items and on the primary set: mean `support_all`, `veto_all` and `drop_h` beside DJ's drop. Two 2 × 2 tables of means, original image and blurred image: box readable or blocked by rest readable or blocked. Figure `fig_support_veto.png` |
| R2, gates | Stop only if D's interval under `none` includes 0. The ratios of mean `loss_evidence` to mean `support_all` and to mean `dj_drop` are reported and not gated |
| R2, sets | Item and photo counts printed after each filter. If the primary present set has fewer than 50 photos: one item per photo from all of them, split in half into discovery and held-out |
| R2, running | Resumable Slurm jobs. Free scratch stays above 5 GB |

`ctrl_status`, as coded in `internals/harness.py` (the counts of R1: 162, 32, 7, 7):

| Value | Rule |
|---|---|
| `ok` | at least one valid control set |
| `big_box` | none valid, and `box_area` above 0.5 |
| `overlapping_boxes` | none valid, `box_area` at most 0.5, and the boxes' summed area above 1.05 times the area of their union |
| `other` | none valid, and neither of the above |

## 14 Dec. R2 run: stopped after 12 items by a full scratch fileset

No R2 result is reported from this entry. The predictions were committed and pushed (`494991a`, 00:06 EST) before the first pass.

| Job | What | Result |
|---|---|---|
| 14402988 | `r2_run.py --limit 2`, to a temporary table, RTX A6000 (ins094) | completed: 235 passes in 43 s, 5.46 passes per second; table checks passed; K-full(all) on the blurred image against `ld_ko_all`, 14 rows: largest gap 0.0 |
| 14402989 | the same with `--limit 3`, resuming | completed: 26 rows read back, 1 item run, 128 passes. The temporary table was deleted |
| 14403005 | `r2_run.py`, 208 items, RTX A6000 (ins094), started 00:14:08 | failed at 00:19:28 with `OSError: [Errno 122] Disk quota exceeded` while writing the table after 16 items. 6.00 passes per second up to then |
| 14403068, 14403108 | `r2_analyze.py --partial`, tests of the analysis code on the saved rows | completed. Their output is not a result |

State of `$VLMCTX_SCRATCH/internals/results/knockout.parquet`: 156 of 2,704 rows (12 of 208 items with their partners), raw pass columns only.

Scratch is the department's `edu` fileset. `df` is `df $VLMCTX_SCRATCH`; the quota lines are `mmlsquota -j edu --block-size M insomnia`.

| Time (EST) | `df` free | Used of limit | In doubt | Limit less used less in doubt | Note |
|---|---|---|---|---|---|
| 13 Dec, after R1 | 29.1 GB | | | | |
| 14 Dec 00:10 | 11.6 GB | | | | |
| 14 Dec 00:18 | 11.4 GB | | | | table written, 12 items |
| 14 Dec 00:19 | | | | | write refused, job 14403005 failed |
| 14 Dec 00:27 | 10,480 MB | 15,718,153 of 15,728,640 MB | 10,484 MB | 3 MB | three 2 MB test writes from a compute node (ins095) all refused: `Disk quota exceeded` |
| 14 Dec 00:31 | 10,480 MB | 15,718,153 of 15,728,640 MB | 10,484 MB | 3 MB | |

| What uses the fileset | Size |
|---|---|
| this project: `envs` 7.4 GB, `hf` 8.3 GB, `data` 105 MB, `outputs` 91 MB, `internals` 1.9 MB | about 16 GB |
| Rach's user total on `edu` | 91.85 GB |
| group `somedu` on `edu` | 13.13 TB |
| files in the fileset | 47,987,360 of 50,000,000 |

Changes made because of this:

| File | Change |
|---|---|
| `internals/harness.py` | `free_gb()` is now `df` free less the fileset quota in doubt (read with `mmlsquota`), so `require_free_space()` stops a job before it writes. It read 0.0 GB from a compute node at 00:34 |
| `internals/scripts/r2_run.py` | a refused write stops the job with a message and leaves the last good table in place |

Check on K-cap from the 12 saved items (a harness check, not a result): for 17 pairs of captions of one item with the same number of caption tokens, `ld_kc` differs by 0.0000. With the caption blocked, only its length reaches the answer.

Queued at 00:36 so that the run restarts only when scratch has room:

| Job | What | State at 00:36 |
|---|---|---|
| 14403158 | `internals/slurm/wait_for_scratch.sh`: reads the fileset quota every 2 minutes, exits 0 once 6,144 MiB is free (limit less used less in doubt) on three polls in a row, gives up after 11.5 h. Writes nothing to scratch | running; first poll 3 MiB |
| 14403159 | `r2_run.py`, submitted with `--dependency=afterok:14403158 --kill-on-invalid-dep=yes` | pending. It resumes from the 12 saved items and checks free space before every write |

## 14 Dec. Decision from Rach: outputs move to home, scratch is read-only

| Item | Decision | Done |
|---|---|---|
| Queued jobs | cancel 14403158 and 14403159 | cancelled at 01:24. The wait job ran 47 min 41 s; it read 3 MiB free at 00:36 and 13 MiB at 01:06 |
| Results root | every table to `internals/results/`, every figure to `internals/report/`, in the repo in home; one variable for the root | `RESULTS_ROOT` in `internals/harness.py`; `RESULTS` and `FIGS` derive from it |
| Scratch | read-only for this project: the env, the model cache and DJ's data are read from it, nothing is written | `internals/slurm/env.sh`: `HF_HUB_CACHE` is the model snapshot on scratch, `HF_HOME` is the job's folder on the node, `HF_HUB_OFFLINE=1`, `PYTHONDONTWRITEBYTECODE=1` |
| Free-space check | on the home quota: stop before a write if under 5 GB is free. No scratch check for jobs that write only to home | `harness.free_gb()` takes the smaller of `df` and the user's home quota less what is used and in doubt |
| Saved rows | copy the 156 rows, test a 2 MB write from a compute node, resubmit | copied, byte-identical (`cmp`); test passed on ins096; run resubmitted as job 14403449 |
| Backup | commit each finished table once its task's Done-when checks pass and if it is under 10 MB. Partial checkpoints stay uncommitted | |
| Packages | if a task needs a package the env lacks, stop and tell Rach | |
| Figure | the layout of `fig_support_veto.png` for a negative veto is accepted | |
| Folder sizes | list the folders directly under `/insomnia001/depts/edu/users/ryc2126/` by size, read only | job 14403450 |

Brief section 7 rule 3 now states this, with the reason.

Where a job writes, from `internals/scripts/check_writes.py` on a compute node (srun job 14403443, ins096, 01:27):

| What | Where |
|---|---|
| tables | `~/vlm_context/internals/results` |
| figures and summaries | `~/vlm_context/internals/report` |
| Slurm logs | `~/vlm_context/logs` |
| temporary files | `/local/slurm-job-<id>` on the node |
| `HF_HOME` (assets, token path, xet, modules) | `/local/slurm-job-<id>/hf_home_<user>` on the node |
| matplotlib config and cache | `~/.config/matplotlib`, `~/.cache/matplotlib` |
| torch hub folder | `~/.cache/torch/hub` |
| read only, on scratch | model cache `hf/hub`, conda env `envs/vlm`, `data`, `outputs/qwen3-vl-4b-instruct` |
| `HF_HUB_OFFLINE`, `sys.dont_write_bytecode` | True, True |
| home quota | 475 MiB used of 51,200 MiB, 1,117 MiB in doubt: 52.0 GB free against the 5 GB limit |
| 2 MB file in `internals/results/` | written and deleted |
| processor loaded from the cache with the Hub offline | yes |
| `internals/results/knockout.parquet` read back | 156 rows, 24 items (12 present, 12 absent) |
