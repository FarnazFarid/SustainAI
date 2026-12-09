# Data dictionary: WaterAI / SustainAI analysis

Produced by water\_routing\_analysis.py. Inputs are the stored per-model runs on the MHMisinfo Gold data (654 videos after removing duplicate video IDs and transcripts under 20 characters). No model was rerun for this analysis. Five models: gemma-2-2b-it, Phi-3-mini-4k-instruct, Qwen2.5-3B-Instruct, Llama-3.2-3B-Instruct (all 2B to 3.8B parameters, loaded in half precision) and gemma-2-9b-it (9B parameters, loaded in 4-bit nf4 quantisation so that it fits on the free Colab T4 GPU). Original files are not modified. All new files are written to a separate folder.

## 1\. Definitions and assumptions

| Term | Definition |
| :---- | :---- |
| Workload | The 654 videos in the order they were originally run. Each model has its own stored run. |
| Correct / incorrect | correct \= (verdict \== expected). `expected` is "yes" for a video the experts labelled as misinformation (label \-1) and "no" otherwise. |
| Invalid output | The first word of the response was not Yes or No (verdict \= "unparseable"). Counted as incorrect. Excluded from TP/FP/FN/TN. Only 1 case (Llama, a refusal on a clean video). |
| energy\_kwh | power\_kw \* duration\_sec / 3600\. This is a GPU-attributable inference-energy estimate, not whole-system energy. power\_kw is the mean of two GPU power readings (before and after generation), so it is approximate. |
| physical\_water\_l / physical\_water\_ml | energy\_kwh \* 1.8 L/kWh (and \* 1000 for ml). 1.8 L/kWh is the reference water-intensity assumption used in this analysis (PHYSICAL\_WUE\_L\_PER\_KWH, configurable). Source: Shehabi et al. (2016), LBNL-1005775, Section 2.3.6, which gives on-site water use of 1.8 L per kWh of total data center site energy (not IT energy alone). PUE is not applied again. |
| regional\_stress\_factor | 1 \+ (Raw BWS \* 2.0). A BWS-derived regional water-stress weight, not a physical conversion. Called WUE\_reg in the manuscript. |
| stress\_adjusted\_ml | physical\_water\_ml \* regional\_stress\_factor. A weighted impact, not a volume of water. |
| Reliability penalty | NOT applied. The old fixed 20% is not added to any water figure. See reliability\_penalty\_test.csv for the empirical comparison. |
| Campus assignment (stored runs) | Round-robin over the 9 campuses in the original order. Because the model's answer and energy do not depend on the campus, physical water for a request is the same whichever campus receives it. |

Raw BWS values used (WRI Aqueduct 4.0 field bws\_score, scale 0 to 5; all nine values checked against the Water Risk Atlas on 24 November 2026, see aqueduct/aqueduct\_verification.csv and aqueduct/aqueduct\_documentation.md): Colossus 2 0.00; MS Fairwater Atlanta 1.17; Meta Prometheus 2.83; Anthropic-Amazon New Carlisle 3.83; MS Fairwater Wisconsin 2.67; Huawei Horinger 5.00; DayOne Nusajaya 0.00; Google Waltham Cross 3.39; Start Campus Sines 4.72.

## 2\. Routing experiment definitions

| Term | Definition |
| :---- | :---- |
| Round-robin | Request t goes to campus (t mod 9\) in the fixed campus order. |
| SustainAI routing | For each eligible campus: score \= predicted\_physical\_water \* regional\_stress\_factor \* exp(gamma). Route to the lowest score. Ties go to the first campus in the fixed order. |
| predicted\_physical\_water | Expanding mean of the actual physical water of all PREVIOUS requests (same model). ASSUMPTION: the routing specification does not define the predictor. The first request has no history; it is routed with predicted water set to 1 (placeholder) and logged as NaN. Because the prediction is the same for every campus at a given step, it does not change which campus wins. |
| gamma update | After the request, for the selected campus only: gamma \= clip((1 \- 0.1) \* gamma \+ 0.1 \* (W\_actual \- W\_predicted) / W\_predicted, \-0.5, 0.5). W\_actual and W\_predicted are physical water. Skipped on the first request. ASSUMPTION: W\_actual and W\_predicted are physical water, not stress-adjusted. |
| feedback multiplier | exp(gamma) |
| Capacity constraint | A campus is eligible if it received fewer than 15 of the previous 49 requests, so that including the current request it has at most 15 of 50 (30%). The same cap of 15 applies during the first 50 requests. |
| Supplementary policies | `sustainai_no_feedback`: same rule with gamma frozen at 0\. `lowest_stress`: always the lowest-stress campus, no cap. Both are extra diagnostics, not the specified comparison. |
| Routing overhead | Mean wall-clock time of the routing decision plus gamma update, per request, measured with perf\_counter inside the replay. Replay speed on the machine running the script, not a measured production proxy. |

## 3\. Files and fields

### `<model>_per_inference.csv` (one row per inference)

model; video\_id; campus (campus used in the stored run); region (same as campus, original name kept); verdict (yes / no / unparseable); expected (yes / no); correct (bool); invalid (bool); duration\_sec (s); power\_kw (kW, GPU); energy\_kwh (kWh); physical\_water\_l (L); physical\_water\_ml (ml); regional\_stress\_factor (unitless); stress\_adjusted\_ml (ml-equivalent, weighted); legacy\_water\_ml (the OLD water\_ml column of the model run files: energy x PUE 1.2 x regional stress factor, plus the old 20% penalty on incorrect answers; kept only for comparison. Corrected on 22 Nov: an earlier version applied the regional factor twice, which overstated this column by 2.1 to 3 times; it is not used in any reported result); legacy\_incorrect\_flag (the old is\_hallucination column); raw\_output (model text, up to 50 new tokens); output\_words (word count of raw\_output); input\_chars (transcript characters given to the model, capped at 3000).

### `model_summary.csv` (one row per model)

n; correct; incorrect; invalid\_outputs; accuracy; total\_ and mean\_ energy\_kwh; total\_ and mean\_ physical\_water\_ml; total\_ and mean\_ stress\_adjusted\_ml; physical\_water\_per\_correct\_ml; stress\_adjusted\_per\_correct\_ml (totals divided by the number of correct outputs); mean\_inference\_time\_s; mean\_gpu\_power\_kw; TP, FP, FN, TN (positive class \= misinformation, predicted positive \= verdict yes); precision; recall; f1; specificity; accuracy\_if\_every\_answer\_was\_No (the accuracy a model would get by answering No to every video; 541 of 654 videos are clean, so 82.7%. A reference point, not a model result). Overhead of the SustainAI controls (priority 3\) is reported separately in priority3\_overhead\_results.csv.

### `reliability_penalty_test.csv`

One row per model, subset and metric. Subsets: all responses; same workload (videos with misinformation only; clean videos only); and an adjusted comparison. Fields: n\_correct, n\_incorrect; mean/sd/median per group; ratio\_incorrect\_over\_correct (mean incorrect divided by mean correct); ratio\_ci95\_low/high (percentile bootstrap, 5000 resamples, seed 42); welch\_t\_p; mann\_whitney\_p; ci\_excludes\_1. Groups with fewer than 5 responses are not tested. The matched row compares wrong and right answers on comparable videos: videos are grouped by true label and by quartile of input length, only groups with at least 5 correct and 5 incorrect answers are kept, both answer groups are weighted to the same group sizes, and the CI is a stratified bootstrap (2000 resamples). It does not control for answer length, so wrong "Yes" answers with longer explanations still add to the ratio. The adjusted row is a log-energy regression with controls for the true label, log(1 \+ output words) and log(1 \+ input characters); its ratio is exp(coefficient of "incorrect") with a bootstrap CI (2000 resamples). physical\_water\_ml is proportional to energy\_kwh, so the water ratios equal the energy ratios. Output length may itself be a consequence of an answer (a Yes answer comes with a longer explanation), so the unadjusted and adjusted ratios answer different questions.

### `routing_comparison.csv` (one row per model and policy)

total and mean physical water; total and mean stress\_adjusted\_ml; stress\_adjusted\_change\_vs\_round\_robin\_pct; correct\_outputs; physical\_water\_per\_correct\_ml; stress\_adjusted\_per\_correct\_ml; largest\_campus\_share\_overall; largest\_campus\_share\_in\_any\_50\_window; routing\_overhead\_us\_per\_request; routing\_overhead\_pct\_of\_mean\_inference\_time; final\_gamma\_range (SustainAI only). correct\_outputs is the same for every policy because a campus does not change the answer.

### `routing_distribution.csv`

Requests and share per campus, per model and policy.

### `routing_requests_log.csv` (one row per request and policy)

policy; t; video\_id; selected\_campus; predicted\_physical\_water\_ml; actual\_energy\_kwh; actual\_physical\_water\_ml; regional\_stress\_factor; stress\_adjusted\_ml; gamma\_before; gamma\_after (for the selected campus); correct.

### `routing_candidates_log.csv` (SustainAI policy only; one row per request and candidate campus)

candidate\_campus; eligible; predicted\_physical\_water\_ml; regional\_stress\_factor; gamma\_before\_routing; feedback\_multiplier\_exp\_gamma; score; selected.

## 4\. Notes for the paper

1. WRI Aqueduct: field bws\_score, scale 0 to 5 (the manuscript must say 0 to 5, not 0 to 1). Source and extraction date, the field definition and the campus mapping are in aqueduct/aqueduct\_documentation.md. Five campuses were located by place name or road name and not by a full street address (Huawei Horinger, DayOne Nusajaya, Start Campus Sines, Google Waltham Cross, Anthropic-Amazon New Carlisle).  
2. The 1.8 L/kWh reference (Shehabi et al. 2016, LBNL-1005775, Section 2.3.6) is on-site water per kWh of total data center site energy. It is applied here to GPU-attributable energy with no PUE, which probably understates facility-level water. State this as a limitation.  
3. gemma-2-9b-it was run in 4-bit quantisation; the other four were not. Quantisation changes inference time and GPU power, so its energy is not strictly comparable with the half-precision models. All five runs used a single NVIDIA T4 GPU.  
4. Energy is GPU-only, from two power readings per inference. Describe it as a GPU-attributable estimate.  
5. The routing is a replay on stored data with simulated campuses. The campus does not affect energy or correctness, so total physical water is identical across policies by construction. Only stress-adjusted impact and the request distribution differ.  
6. The prediction method for predicted\_physical\_water is an assumption (see section 2). For the first request there is no history, so a prediction of 1 mL is used and gamma is not updated.
