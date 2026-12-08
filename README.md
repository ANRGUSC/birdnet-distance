# Distance-Dependent Acoustic Degradation and BirdNET Recognition of Bird Calls

**Hasmik Gharibyan and Bhaskar Krishnamachari**

This repository accompanies a controlled playback experiment in which standardized 10-s excerpts from 20 bird species were played through one speaker and recorded at seven distances from 0.3 to 14.6 m (1–48 ft). The same recordings were evaluated with acoustic measurements and BirdNET under four geographic/seasonal metadata configurations.

The repository contains the authors' existing analysis scripts and permitted derived outputs. It does not redistribute Macaulay Library source audio or the playback and recorded WAV files. The downstream calculations that use saved CSVs can therefore be verified from a clone; audio-dependent preprocessing, BirdNET inference, and acoustic feature extraction require authorized audio supplied by the reader.

## Clone and create the tested environment

Windows PowerShell commands:

```powershell
git clone https://github.com/ANRGUSC/birdnet-distance.git
Set-Location .\birdnet-distance
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install numpy==2.4.6 pandas==3.0.3 scipy==1.17.1 soundfile==0.14.0 matplotlib==3.11.0 birdnet-analyzer==2.3.0 pyserial==3.5
python -c "import numpy,pandas,scipy,soundfile,matplotlib,birdnet_analyzer,serial; print('environment imports OK')"
```

The fresh-clone verification used Python 3.11.9 and the package versions above. These are **verified test-environment versions**, not a claim about every package version historically used to generate the archived outputs. The historical package versions were not recorded in the saved files. The archived BirdNET parameter CSVs do record the analysis settings: 48-kHz model input, 3-s segments, zero overlap, 1-s minimum segment, 0–15 kHz bandpass, audio speed 1.0, merged consecutive detections, 600-s splitting, and the default classifier.

All distance-experiment commands below must be run from:

```powershell
Set-Location ".\data\Birdsongs Sampling with Normalized Songs"
```

All source-preparation commands must instead be run from:

```powershell
Set-Location ".\data\Original Audio"
```

## What can be verified from the public clone

| Operation | Public-clone status | Reason |
|---|---|---|
| Re-evaluate archived BirdNET detections with script 06 | Verified | Required raw result CSVs and annotations are included. |
| Recreate the screening-threshold audit with script 08 | Verified | The recording-level acoustic CSV is included. |
| Calculate and compare every Table 4 and Table 5 entry | Verified | Exact calculation procedures and results are below. |
| Re-run source-audio preprocessing | Blocked | Authorized source and intermediate WAV files are not distributed. |
| Re-run BirdNET inference with script 05 | Blocked | Prepared distance-recording WAV files are not distributed. |
| Re-run acoustic extraction with script 09 | Blocked | Distance recordings and environment-reference WAV files are not distributed. |

## Source-audio preprocessing workflow

This section documents the existing numbered scripts in dependency order. “Required” means required to create the playback stimuli used by the distance experiment; “QC/optional” means it reviews or validates a required output but does not create a Table 4 or Table 5 input itself.

Before script 01, manually select and extract one 10-s excerpt per species into `Trimmed/`. Listen to each excerpt and inspect its spectrogram, then enter the target-vocalization intervals in `bird_active_call_ranges.csv` as semicolon-separated `start-end` values. The extraction script used before this stage is not present in this repository.

1. **Review active intervals — QC/optional**

   ```powershell
   python .\01_interval_review_spectrograms.py
   ```

   Inputs: `Trimmed/*.wav` and `bird_active_call_ranges.csv`. Output: interval-marker plots in `interval_review_spectrograms/`. Correct the CSV manually if the marked onsets or offsets do not match the target calls.

2. **Estimate frequency ranges — required input to filtering**

   ```powershell
   python .\02_identify_bird_frequency_ranges.py
   ```

   Inputs: the annotated CSV and the same 10-s excerpts. This script currently names its audio folder `Audio/`, whereas the other preparation scripts use `Trimmed/`; place an authorized copy of the excerpts at the configured path or review that explicit path setting before running. Outputs include `Frequency Range Results/bird_frequency_ranges.csv` and spectrograms.

   This is followed by a **manual annotation step**: inspect/listen to the plots and fill `final_filter_low_hz`, `final_filter_high_without_harmonics_hz`, `final_filter_high_with_harmonics_hz`, and `harmonic_test_required`. The copy of this CSV under `Original Audio/Frequency Range Results/` retains initial estimates but has blank final fields. The completed 20-row annotation table is preserved at `../Birdsongs Sampling with Normalized Songs/bird_frequency_ranges.csv`; it must be reviewed before using it as the completed handoff.

3. **Review final filter boundaries — QC/optional**

   ```powershell
   python .\03_review_final_frequency_boundaries.py
   ```

   Input: completed filter annotations and `Trimmed/*.wav`. Outputs: cutoff-review plots and `Frequency Range Results/filtering_boundary_review/cutoff_review_report.csv`. This script does not fill or revise the annotations.

4. **Create the filtering branches — required**

   ```powershell
   python .\04_filter_and_measure_two_branches.py
   ```

   Inputs: `Trimmed/*.wav` and the completed annotation table. It applies sixth-order filtering and writes all 20 excerpts to `Filtered_Without_Harmonics/Audio/`; species marked for harmonic testing also go to `Filtered_With_Harmonics/Audio/`. It writes the corresponding RMS reports.

5. **Review and validate filtering — QC/optional**

   ```powershell
   python .\05_review_filtering_results.py
   python .\06_validate_filter_bandpower.py
   ```

   Outputs: before/after review plots, `filtering_comparison_report.csv`, and `filter_bandpower_validation.csv`. Resolve failures before continuing.

6. **Select a mono channel and resample — required**

   ```powershell
   python .\07_analyze_trimmed_and_convert_filtered_to_mono.py
   ```

   Inputs: both filtered `Audio/` branches, `Trimmed/`, and completed annotations. The existing rules choose/average channels, resample to 44.1 kHz, and write PCM16 WAVs to each branch's `Mono_Audio/`. Channel decisions are written to `Frequency Range Results/mono_channel_selection_report.csv`.

   Validate the conversion (QC/optional):

   ```powershell
   python .\08_validate_mono_and_resampling.py
   ```

7. **Silence inactive regions and apply boundary fades — required**

   ```powershell
   python .\09_silence_and_fade_two_branches.py
   ```

   Input: `Mono_Audio/` plus active intervals. Samples outside the active intervals are zeroed and 8-ms fades are applied. Outputs: `Silenced_Audio/` for each branch and `silencing_two_branches_report.csv`.

   Validate and plot the silenced audio (QC/optional):

   ```powershell
   python .\10_validate_and_plot_silenced_audio.py
   ```

8. **Normalize active-call level — required**

   ```powershell
   python .\11_normalize_and_review.py
   ```

   Input: each branch's `Silenced_Audio/`. It targets −25 dBFS RMS over active-call samples, enforces a −1 dBFS peak ceiling, and writes PCM16 files to each branch's `Normalized_Audio/`, plus normalization reports and review plots.

   Validate the normalized files (QC/optional):

   ```powershell
   python .\12_validate_normalization_and_generate_spectrograms.py
   ```

9. **Cross-stage validation — QC/optional**

   ```powershell
   python .\13_all_stage_comparison.py
   ```

   This checks format, duration, levels, peaks, inactive samples, and changes across the trimmed, filtered, mono, silenced, and normalized stages.

10. **Compare harmonic branches — optional analysis used to review branch choice**

    ```powershell
    python .\14_run_birdnet_harmonic_comparison.py
    python .\15_evaluate_birdnet_harmonic_comparison.py
    ```

    These scripts run and compare four BirdNET metadata configurations for the available normalized branches. Saved results include `BirdNET_Harmonic_Comparison/Comparison_Reports/preferred_branch_by_bird.csv`.

The distance workflow expects one final normalized WAV per species in `data/Birdsongs Sampling with Normalized Songs/Normalized_Audio/`. No existing script in this repository assembles those final per-species files from the branch folders, and the final WAVs are not distributed. This manual branch-selection/copy handoff is therefore a preprocessing reproducibility gap. Once authorized files are placed there, script 00 concatenates them into the playback sequence:

```powershell
Set-Location "..\Birdsongs Sampling with Normalized Songs"
python .\00_combine_birdsongs.py
```

Scripts 01 and 04 in the distance folder then perform hardware-guided acquisition and 48-ft segmentation. Scripts 02, 03, and `04_validate_recordings.py` are review/validation steps. These stages create `Birdsongs Recordings/<distance>/*.wav`, which scripts 05 and 09 require.

## Table 4: BirdNET recognition

### Recalculate the study results

The included BirdNET CSV files contain predictions from our experiment. To evaluate those predictions, run the following command from `data/Birdsongs Sampling with Normalized Songs`:

```powershell
python .\06_evaluate_birdnet_results.py
```

Required inputs:
- `BirdNET_Results/01_raw/<experiment>/BirdNET_CombinedTable.csv`
- `bird_active_call_ranges.csv`

The script generates evaluation CSVs, including:

`BirdNET_Results/03_report_tables/summary_by_distance.csv`

For each experiment and distance, this summary contains:
- `recording_count`: number of evaluated recordings.
- `mean_top1_accuracy`: accuracy using mean aggregation.
- `max_top1_accuracy`: accuracy using maximum aggregation.

To obtain the values displayed in Table 4:
- Correct count = accuracy × `recording_count`, rounded to the nearest integer.
- Percentage = accuracy × 100.

The study distances of 1, 4, 8, 12, 24, 36, and 48 ft correspond to the displayed labels of 0.3, 1.2, 2.4, 3.7, 7.3, 11.0, and 14.6 m.

### Analyzing other recordings

To evaluate your own recordings, first follow the recording-preparation instructions and run `05_run_birdnet_experiments.py` to generate BirdNET predictions. Then run script 06 with the corresponding annotations and settings.

The study used four metadata configurations: E1, no metadata; E2, week 27; E3, Los Angeles coordinates; and E4, both location and week 27.

Different recordings, annotations, or settings will produce different results.

### Study results

The tables below show the results reported in the manuscript. These values can be recalculated from the included study CSV files; they are not expected results for other recordings.

Mean aggregation:

| Distance (m) | E1 | E2 | E3 | E4 |
|---:|---:|---:|---:|---:|
| 0.3 | 19/20 | 19/20 | 19/20 | 19/20 |
| 1.2 | 20/20 | 20/20 | 20/20 | 20/20 |
| 2.4 | 19/20 | 19/20 | 20/20 | 20/20 |
| 3.7 | 20/20 | 20/20 | 20/20 | 20/20 |
| 7.3 | 19/20 | 19/20 | 20/20 | 20/20 |
| 11.0 | 18/20 | 18/20 | 19/20 | 19/20 |
| 14.6 | 16/20 | 16/20 | 18/20 | 18/20 |

Maximum aggregation:

| Distance (m) | E1 | E2 | E3 | E4 |
|---:|---:|---:|---:|---:|
| 0.3 | 19/20 | 19/20 | 19/20 | 19/20 |
| 1.2 | 19/20 | 19/20 | 19/20 | 19/20 |
| 2.4 | 19/20 | 19/20 | 20/20 | 20/20 |
| 3.7 | 19/20 | 19/20 | 20/20 | 20/20 |
| 7.3 | 19/20 | 19/20 | 20/20 | 20/20 |
| 11.0 | 17/20 | 17/20 | 18/20 | 18/20 |
| 14.6 | 15/20 | 15/20 | 18/20 | 18/20 |

## Table 5: heuristic screening and descriptive spectral statistics

The manuscript calls `environment_adjusted_snr_db` a **heuristic screening score**, denoted `H_env`, rather than a calibrated acoustic SNR. The source plot and existing code retain the older SNR-oriented field names. The score combines digital mean-square estimates from normalized source audio and recorder audio, adds the source term at unity gain, and holds that term fixed across distance. Because the source and recorder values use different digital scales, interpreting the source contribution as acoustic power at the microphone would require calibration of the speaker, propagation path, microphone, and recording gain. The ≥3 dB rule therefore selects a subset for descriptive statistics; it is not a physical received-SNR threshold. Recognition results use all 20 recordings at each distance.

### Generate the recording-level input and threshold audit

Audio-dependent script 09 generates `Acoustic_Results/acoustic_by_recording.csv`:

```powershell
python .\09_analyze_acoustic_metrics_environment_snr_threshold3.py
```

It requires `Birdsongs Recordings/`, `bird_active_call_ranges.csv`, `bird_frequency_ranges.csv`, and the environment-reference audio configured at `../Original Audio/Filtered_With_Harmonics/Normalized_Audio_for_Environment_SNR/`. The public clone includes the resulting 140-row CSV but not those WAV inputs.

Script 08 audits candidate screening thresholds of 0, 3, 6, and 10 dB:

```powershell
python .\08_find_snr_reliability_threshold.py
```

In the fresh-clone test, it regenerated seven plots and four CSVs byte-for-byte. It confirmed 128 finite scores and 112 recordings meeting the 3 dB criterion. Script 08 does **not** create Table 5.

## Table 5: Heuristic screening and descriptive spectral statistics

Table 5 summarizes acoustic measurements for recordings selected using a heuristic screening score. This score is stored as `environment_adjusted_snr_db` in the CSV files; it is not a calibrated measurement of received acoustic SNR.

The score combines digital mean-square estimates from source and recorder audio, with the source contribution held fixed across distances. The ≥3 dB criterion selects a subset for descriptive acoustic statistics. It does not apply to Table 4, which evaluates all 20 recordings at each distance.

### Recalculate the study results

The included file `Acoustic_Results/acoustic_by_recording.csv` contains the study's recording-level acoustic measurements.

To calculate the Table 5 values from this CSV:

1. Keep rows with `status` equal to `OK`.
2. Group the rows by distance.
3. Count the finite values of `environment_adjusted_snr_db` for the “Finite score” column. Exclude missing values and positive or negative infinity.
4. Select recordings with a finite score ≥3.0 dB and count them for the “Score ≥3 dB” column.
5. For those selected recordings, calculate:
   - The median of `frequency_distortion_index_db`.
   - The median of `usable_high_edge_change_hz`.
6. Display FDI to two decimal places and upper-edge change to the nearest whole hertz.

The study distances of 1, 4, 8, 12, 24, 36, and 48 ft correspond to the displayed labels of 0.3, 1.2, 2.4, 3.7, 7.3, 11.0, and 14.6 m.

These final grouping and median calculations are performed separately; the existing scripts do not directly generate the formatted Table 5.

### Review the screening thresholds

From `data/Birdsongs Sampling with Normalized Songs`, run:

```powershell
python .\08_find_snr_reliability_threshold.py
```

This script reads `Acoustic_Results/acoustic_by_recording.csv` and compares candidate thresholds of 0, 3, 6, and 10 dB. It generates threshold-comparison CSVs and diagnostic plots; it does not generate Table 5.

### Analyzing other recordings

To generate acoustic measurements for your own recordings, follow the preparation instructions and run:

```powershell
python .\09_analyze_acoustic_metrics_environment_snr_threshold3.py
```

Run this command from `data/Birdsongs Sampling with Normalized Songs`.

Required inputs:
- `Birdsongs Recordings/`
- `bird_active_call_ranges.csv`
- `bird_frequency_ranges.csv`
- Environment-reference audio at the path configured in the script:
  `../Original Audio/Filtered_With_Harmonics/Normalized_Audio_for_Environment_SNR/`

The script generates `Acoustic_Results/acoustic_by_recording.csv`. Apply the calculation steps above to summarize the new measurements by distance.

The public repository includes the study's measurement CSV but omits the required WAV inputs. Different recordings and settings will produce different results.

### Study results

The table below reports the manuscript results, which can be recalculated from the included study CSV.

| Distance (m) | Finite score | Score ≥3 dB | Median FDI (dB) | Median upper-edge change (Hz) |
|---:|---:|---:|---:|---:|
| 0.3 | 20 | 20 | 0.00 | 0 |
| 1.2 | 20 | 20 | 5.35 | -109 |
| 2.4 | 20 | 20 | 6.71 | -360 |
| 3.7 | 20 | 19 | 5.50 | -279 |
| 7.3 | 20 | 19 | 4.45 | -197 |
| 11.0 | 19 | 13 | 4.59 | -117 |
| 14.6 | 9 | 1 | 10.47 | 285 |

The 14.6-m row contains only one selected recording, so its values describe that recording rather than a typical result across species.

## Applying the workflow to another dataset

Use authorized source audio and retain the folder/CSV schemas expected by the scripts. Recreate the active-call intervals and frequency-boundary annotations, acquire a complete recording set, then run the required preparation, BirdNET, evaluation, acoustic, and threshold-audit stages. Review every explicit settings block when species, distances, location, week, hardware, sampling parameters, or software versions differ. Different data are expected to produce different table values; the manuscript tables above validate this study only.

## Source recordings and rights

The source excerpts came from the Cornell Lab of Ornithology's Macaulay Library. Contributors retain copyright, so audio is not redistributed here without separate public-redistribution permission.

| Dataset label | Media ID | Recordist / contributor |
|---|---|---|
| American Robin | ML168300 | Wil Hershberger |
| Anna's Hummingbird | ML197952 | Bob McGuire |
| Barn Swallow | ML63124 | Dave Herr |
| Bewick's Wren | ML191106 | Wil Hershberger |
| Black Phoebe | ML182034971 | Bob Hasenick |
| California Towhee | ML187038 | Bob McGuire |
| Dark-eyed Junco | ML27611071 | Jay McGowan |
| European Starling | ML14861 | Peter Paul Kellogg |
| Hooded Oriole | ML245074981 | Rose Ann Rowlett |
| House Finch | ML22938 | William R. Fish |
| House Sparrow | ML138707321 | Brad Walker |
| Lesser Goldfinch | ML219156941 | Bob Hasenick |
| Mourning Dove | ML166991841 | Wil Hershberger |
| Northern House Wren | ML107106211 | Brad Walker |
| Northern Mockingbird | ML534473 | Wil Hershberger |
| Northern Yellow Warbler | ML57524601 | Jay McGowan |
| Oak Titmouse | ML88772 | Nathaniel Young |
| Rock Pigeon | ML44449551 | Paul Marvin |
| Song Sparrow | ML43973911 | Matthew D. Medler |
| Spotted Towhee | ML55077 | Kevin J. Colver |

Request public reuse through the Macaulay Library and follow the applicable license or permission terms. Manuscript drafts, reviewer notes, cover letters, and submission paperwork are not part of this public repository.
