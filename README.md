# Distance-Dependent Acoustic Degradation and BirdNET Recognition of Bird Calls

**Hasmik Gharibyan and Bhaskar Krishnamachari**

This repository accompanies a controlled playback experiment in which standardized 10-s excerpts from 20 bird species were played through one speaker and recorded at seven distances from 0.3 to 14.6 m (1–48 ft). The workflow measures acoustic degradation and evaluates BirdNET recognition under four geographic/seasonal metadata settings.

## Reproducibility status

The repository preserves the authors' existing scripts and permitted derived study inputs. It does **not** redistribute the Macaulay Library source audio or the derived playback/recording WAV files. Consequently:

- The downstream BirdNET evaluation (`06_evaluate_birdnet_results.py`) is reproducible from the archived raw BirdNET CSVs.
- The SNR-threshold audit (`08_find_snr_reliability_threshold.py`) is reproducible from the archived acoustic recording CSV.
- Rerunning BirdNET inference (`05_run_birdnet_experiments.py`) and acoustic feature extraction (`09_analyze_acoustic_metrics_environment_snr_threshold3.py`) is blocked until an authorized user supplies the omitted audio in the documented paths.
- No existing script emits the manuscript-formatted Tables 4 and 5. Script 06 emits the Table 4 accuracy fractions in `summary_by_distance.csv`; script 09 emits the recording-level values underlying Table 5. The final count/median aggregation and manuscript formatting are therefore a documented gap. No replacement script or hard-coded table generator has been added.

The tables below are reference results copied from the manuscript, not generated files.

## Reference result: Table 4

Recording-level top-1 accuracy. E1: no metadata; E2: week 27; E3: Los Angeles location; E4: week 27 and Los Angeles location.

Mean aggregation:

| Distance (m) | E1 | E2 | E3 | E4 |
|---:|---:|---:|---:|---:|
| 0.3 | 19/20 (95%) | 19/20 (95%) | 19/20 (95%) | 19/20 (95%) |
| 1.2 | 20/20 (100%) | 20/20 (100%) | 20/20 (100%) | 20/20 (100%) |
| 2.4 | 19/20 (95%) | 19/20 (95%) | 20/20 (100%) | 20/20 (100%) |
| 3.7 | 20/20 (100%) | 20/20 (100%) | 20/20 (100%) | 20/20 (100%) |
| 7.3 | 19/20 (95%) | 19/20 (95%) | 20/20 (100%) | 20/20 (100%) |
| 11.0 | 18/20 (90%) | 18/20 (90%) | 19/20 (95%) | 19/20 (95%) |
| 14.6 | 16/20 (80%) | 16/20 (80%) | 18/20 (90%) | 18/20 (90%) |

Maximum aggregation:

| Distance (m) | E1 | E2 | E3 | E4 |
|---:|---:|---:|---:|---:|
| 0.3 | 19/20 (95%) | 19/20 (95%) | 19/20 (95%) | 19/20 (95%) |
| 1.2 | 19/20 (95%) | 19/20 (95%) | 19/20 (95%) | 19/20 (95%) |
| 2.4 | 19/20 (95%) | 19/20 (95%) | 20/20 (100%) | 20/20 (100%) |
| 3.7 | 19/20 (95%) | 19/20 (95%) | 20/20 (100%) | 20/20 (100%) |
| 7.3 | 19/20 (95%) | 19/20 (95%) | 20/20 (100%) | 20/20 (100%) |
| 11.0 | 17/20 (85%) | 17/20 (85%) | 18/20 (90%) | 18/20 (90%) |
| 14.6 | 15/20 (75%) | 15/20 (75%) | 18/20 (90%) | 18/20 (90%) |

## Reference result: Table 5

Descriptive spectral statistics. FDI and upper-edge change are medians among recordings with a finite environment-adjusted SNR of at least 3 dB, relative to the corresponding 0.3-m recording.

| Distance (m) | Finite score | Score ≥3 dB | FDI (dB) | Upper-edge change (Hz) |
|---:|---:|---:|---:|---:|
| 0.3 | 20 | 20 | 0.00 | 0 |
| 1.2 | 20 | 20 | 5.35 | -109 |
| 2.4 | 20 | 20 | 6.71 | -360 |
| 3.7 | 20 | 19 | 5.50 | -279 |
| 7.3 | 20 | 19 | 4.45 | -197 |
| 11.0 | 19 | 13 | 4.59 | -117 |
| 14.6 | 9 | 1 | 10.47 | 285 |

## Environment

Run commands from:

```text
data/Birdsongs Sampling with Normalized Songs
```

The tested study environment used Python 3.11.9, BirdNET-Analyzer 2.4.0, NumPy 2.4.6, pandas 3.0.3, SciPy 1.17.1, SoundFile 0.14.0, and Matplotlib 3.11.0. Scripts 01 and 05 also depend on hardware/BirdNET-specific packages imported by those files. Exact BirdNET settings are embedded in script 05: `top_n=20`, `min_conf=0.01`, eight threads, batch size one, and four metadata configurations using Los Angeles coordinates (34.0522, -118.2437) and week 27.

## Verified workflow for Table 4

### 1. Prepare the 20 normalized source excerpts — blocked in a public clone

Existing script and command:

```powershell
py -3.11 .\00_combine_birdsongs.py
```

Required input: one authorized normalized source WAV per species in `Normalized_Audio/`. The script validates and concatenates them into `Combined_Bird_Calls.wav`. This combined playback file is used during acquisition. The source audio is omitted from this public repository.

### 2. Acquire recordings at the seven distances — hardware/manual step, blocked

Existing script and command:

```powershell
py -3.11 .\01_data_collection_birdsongs_1by1.py
```

Required preparation: the study speaker/recorder hardware, serial connection and settings declared near the top of script 01, standardized playback level, and manual placement at 1, 4, 8, 12, 24, 36, and 48 ft. The script prompts the operator and writes WAV files under `Birdsongs Recordings/<distance>/`. This is experimental acquisition, not a deterministic computation from the public files.

For the 48-ft recording, the study used manually selected regions in `search_regions.csv`:

```powershell
py -3.11 .\04_align_48ft_from_manual_search_regions.py
```

It requires `Distance_Recordings/D07_48FT.WAV` and writes per-species WAVs to `Birdsongs Recordings/48ft/`. Scripts 02 and 03 create review spectrograms; script 04_validate_recordings.py checks the assembled recordings and writes `Recording_Validation/*.csv`. These preparation scripts do not generate either table.

### 3. Run the four BirdNET experiments — blocked without authorized WAVs

```powershell
py -3.11 .\05_run_birdnet_experiments.py
```

Inputs: the complete `Birdsongs Recordings/` tree from step 2 and BirdNET-Analyzer 2.4.0. The script runs E1–E4 and writes combined raw result CSVs under `BirdNET_Results/01_raw/<experiment>/`. Those raw CSVs are the next step's input. Copies of the study's raw CSV outputs are included, so downstream evaluation can be tested without redistributing audio.

### 4. Evaluate BirdNET results — verified

```powershell
py -3.11 .\06_evaluate_birdnet_results.py
```

Inputs: `BirdNET_Results/01_raw/<experiment>/` and `bird_active_call_ranges.csv`. Important settings are the four experiment names, seven-distance order, 0.25-s minimum active overlap, and the House Wren/Yellow Warbler name mappings declared at the top of the script.

Outputs:

- `BirdNET_Results/02_evaluated/birdnet_by_recording.csv`
- `BirdNET_Results/02_evaluated/birdnet_by_window.csv`
- `BirdNET_Results/03_report_tables/summary_by_distance.csv`
- `BirdNET_Results/03_report_tables/summary_by_species_distance.csv`
- `BirdNET_Results/03_report_tables/metadata_comparison.csv`

`summary_by_distance.csv` contains the mean- and maximum-aggregation top-1 accuracy fractions underlying Table 4. For this study each experiment/distance has 20 recordings, so the manuscript displays each fraction as a correct count out of 20. The script does not produce the final manuscript count table.

Fresh-clone test result: Python 3.11 regenerated all five CSV outputs byte-for-byte (SHA-256) identical to the committed study outputs (560 recording rows and 2240 active-window rows).

Optional next step:

```powershell
py -3.11 .\07_plot_birdnet_results.py
```

Script 07 reads `birdnet_by_recording.csv` and creates diagnostic figures; it is not required for Table 4.

## Table 5 workflow and verification status

### 1. Compute recording-level acoustic metrics — blocked without authorized WAVs

```powershell
py -3.11 .\09_analyze_acoustic_metrics_environment_snr_threshold3.py
```

Inputs:

- `Birdsongs Recordings/` from the acquisition/preparation steps
- `../Original Audio/Filtered_With_Harmonics/Normalized_Audio_for_Environment_SNR/`
- `bird_active_call_ranges.csv`
- `bird_frequency_ranges.csv`

Settings embedded in script 09 include equal-energy bands, automatic alignment disabled, 0.50-s maximum alignment shift, a 0.10-s Welch window, 50% overlap, 1st/99th-percentile spectral edges, and `FDI_RELIABLE_SNR_THRESHOLD_DB = 3.0`.

Outputs include `Acoustic_Results/acoustic_by_recording.csv`, band definitions, and background-noise summaries. `acoustic_by_recording.csv` is the recording-level source for Table 5. The permitted study CSV is included, but the audio inputs are not.

### 2. Audit the selected SNR threshold — verified

```powershell
py -3.11 .\08_find_snr_reliability_threshold.py
```

Input: `Acoustic_Results/acoustic_by_recording.csv`. The script compares 0, 3, 6, and 10 dB candidate thresholds and writes plots plus:

- `SNR_Threshold_Analysis/candidate_threshold_comparison.csv`
- `SNR_Threshold_Analysis/snr_bin_diagnostics.csv`
- `SNR_Threshold_Analysis/snr_by_distance_summary.csv`
- `SNR_Threshold_Analysis/recordings_sorted_by_snr.csv`

These outputs document the threshold review. Script 08 does not calculate the exact Table 5 rows.

Fresh-clone test result: Python 3.11 regenerated all seven plots and four CSV outputs byte-for-byte (SHA-256) identical to the committed study outputs.

### 3. Form the manuscript table — existing-script gap

No existing script found in this repository groups the `status == "OK"` rows by distance, counts finite `environment_adjusted_snr_db` values, selects values at least 3 dB, and reports the selected medians of `frequency_distortion_index_db` and `usable_high_edge_change_hz`. That aggregation yields the manuscript reference values above when applied to the archived study CSV, but it currently exists only as a manuscript-analysis step. Per the repository policy, no new generator has been added and no existing analysis script has been modified silently.

Script 10 consumes the acoustic and BirdNET recording tables to create figures and plot-data CSVs:

```powershell
py -3.11 .\10_create_plots.py
```

It additionally requires the omitted recording audio for PSD plots and does not fill the Table 5 aggregation gap.

## Applying the workflow to another dataset

Use authorized source audio, retain the folder and CSV schemas expected by the scripts, and edit only the explicit settings blocks when your species, distances, location, week, hardware, or sampling parameters differ. Recreate active-call intervals and frequency ranges for the new excerpts, acquire a complete recording set, then run the applicable preparation, BirdNET, evaluation, acoustic, and threshold-audit steps above. Different recordings and metadata are expected to produce different numerical results; the manuscript tables are validation references for this study, not expected outputs for other data.

Before changing an existing script, document the reason and expected effect, preserve the original, and rerun validation. In particular, changing BirdNET versions/model files, metadata, confidence threshold, active intervals, frequency bands, alignment, or the 3 dB reliability threshold changes the analysis definition.

## Source recordings and rights

The source excerpts came from the Cornell Lab of Ornithology's Macaulay Library. Contributors retain copyright, so audio is not redistributed here without separate public-redistribution permission.

| Dataset label | Media ID | Recordist / contributor |
|---|---|---|
| American Robin | [ML168300](https://macaulaylibrary.org/asset/168300) | Wil Hershberger |
| Anna's Hummingbird | [ML197952](https://macaulaylibrary.org/asset/197952) | Bob McGuire |
| Barn Swallow | [ML63124](https://macaulaylibrary.org/asset/63124) | Dave Herr |
| Bewick's Wren | [ML191106](https://macaulaylibrary.org/asset/191106) | Wil Hershberger |
| Black Phoebe | [ML182034971](https://macaulaylibrary.org/asset/182034971) | Bob Hasenick |
| California Towhee | [ML187038](https://macaulaylibrary.org/asset/187038) | Bob McGuire |
| Dark-eyed Junco | [ML27611071](https://macaulaylibrary.org/asset/27611071) | Jay McGowan |
| European Starling | [ML14861](https://macaulaylibrary.org/asset/14861) | Peter Paul Kellogg |
| Hooded Oriole | [ML245074981](https://macaulaylibrary.org/asset/245074981) | Rose Ann Rowlett |
| House Finch | [ML22938](https://macaulaylibrary.org/asset/22938) | William R. Fish |
| House Sparrow | [ML138707321](https://macaulaylibrary.org/asset/138707321) | Brad Walker |
| Lesser Goldfinch | [ML219156941](https://macaulaylibrary.org/asset/219156941) | Bob Hasenick |
| Mourning Dove | [ML166991841](https://macaulaylibrary.org/asset/166991841) | Wil Hershberger |
| Northern House Wren | [ML107106211](https://macaulaylibrary.org/asset/107106211) | Brad Walker |
| Northern Mockingbird | [ML534473](https://macaulaylibrary.org/asset/534473) | Wil Hershberger |
| Northern Yellow Warbler | [ML57524601](https://macaulaylibrary.org/asset/57524601) | Jay McGowan |
| Oak Titmouse | [ML88772](https://macaulaylibrary.org/asset/88772) | Nathaniel Young |
| Rock Pigeon | [ML44449551](https://macaulaylibrary.org/asset/44449551) | Paul Marvin |
| Song Sparrow | [ML43973911](https://macaulaylibrary.org/asset/43973911) | Matthew D. Medler |
| Spotted Towhee | [ML55077](https://macaulaylibrary.org/asset/55077) | Kevin J. Colver |

For public reuse, request media through the Macaulay Library and follow the applicable license or permission terms.

## Repository scope

This public repository contains research code, derived data, diagnostics, and reproducibility material only. Manuscript drafts, reviewer notes, tracked changes, cover letters, and submission paperwork remain private.
