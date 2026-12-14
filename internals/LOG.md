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
