# SustainAI Results

This directory contains experimental results from SustainAI,
a research project investigating language model performance,
energy consumption, and estimated water use during AI inference.

The research evaluates five open-weight language models using
654 mental-health misinformation cases per model.

Two experimental configurations are preserved separately to
support transparency, reproducibility, and comparison.

## 1. Original Experiments

**Folder:** `original/`

This folder contains the results used in the original
SustainAI research manuscript.

The experiments evaluated five language models:

- Gemma 2 2B
- Gemma 2 9B (4-bit NF4 quantisation)
- Phi-3 Mini
- Qwen 2.5 3B
- Llama 3.2 3B

The original experiments used FP16/BF16 precision for four
models and 4-bit NF4 quantisation for Gemma 9B.

### Available Results

- Original model-level inference records
- Model performance and environmental summaries
- Physical water consumption estimates
- Regional water-stress analysis
- Offline routing simulation results
- Statistical comparisons of correct and incorrect predictions

The `data_dictionary.md` file documents the variables,
calculations, assumptions, and limitations.

### Related Code

- `../../code/original_experiment.ipynb`
- `../../code/water_routing_analysis.py`

## 2. Revised Experiments

**Folder:** `revised/`

This folder contains results from a subsequent evaluation
using updated experimental configurations.

The revised experiment evaluates the same five language models.

### Available Results

- Individual model performance summaries
- Combined five-model summary
- Correct-versus-incorrect environmental comparisons
- Estimated GPU energy consumption
- Estimated water consumption per inference
- Environmental water cost per correct answer

### Important Note on Gemma 9B

The revised Gemma 9B model summary contains 654 evaluations.

However, its available correct-versus-incorrect comparison
is based on a separate 30-case pilot experiment.

These results should not be treated as equivalent datasets.

### Related Code

- `../../code/revised_five_model_experiment.ipynb`

## 3. Methodological Differences

The original and revised experiments use different
configurations and analysis procedures.

Key differences include:

| Component | Original | Revised |
|-----------|----------|---------|
| Models | Five | Five |
| Gemma 9B | 4-bit NF4 | FP16/BF16 |
| GPU energy | Two-point power sampling | Two-point power sampling |
| Water estimation | Original analysis methodology | PUE-adjusted reference estimate |
| Regional water stress | Included | Not included |
| Routing simulation | Included | Not included |
| Incorrect-answer penalty | Excluded from final analysis | Not applied |

Results from the two configurations should not be
treated as directly interchangeable.

## 4. Environmental Measurement Limitations

GPU energy consumption is approximated using power readings
taken immediately before and after model inference.

The estimates do not include all infrastructure components,
such as CPU, memory, networking, or embodied environmental impacts.

Water consumption is modelled using reference assumptions.
It is not directly measured at data centres.

Regional water-stress calculations use modelled geographic
scenarios rather than actual inference deployments.

The results should therefore be interpreted as exploratory
environmental estimates, not verified operational measurements.

## 5. Reproducibility

To reproduce the original manuscript analysis, use:

1. The original experimental notebook.
2. The original model-level inference datasets.
3. The water and routing analysis script.
4. The corresponding analysis assumptions.

The revised experiments are retained separately to document
subsequent methodological development.

The repository preserves both configurations to support
independent examination of the research methods and results.

## 6. Research Purpose

SustainAI investigates how the environmental costs of AI
inference can be made more visible and understandable.

The research aims to support more informed decisions about
AI model selection, resource consumption, and the potential
environmental consequences of AI deployment.

The broader goal is to help researchers, developers,
policymakers, and communities understand and question
the environmental costs associated with AI technologies.
