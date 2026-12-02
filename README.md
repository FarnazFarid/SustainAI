# SustainAI

## Open Infrastructure for Environmentally Accountable AI

**SustainAI** is a research project exploring how the environmental impact of generative AI, particularly energy and water use during AI inference, can be made more visible, measurable and actionable.

## Run the Prototype

The SustainAI experimental notebook can be viewed on GitHub or opened directly in Google Colab.

[Open SustainAI in Google Colab](https://colab.research.google.com/github/FarnazFarid/SustainAI/blob/main/SustainAI.ipynb)

## Current Prototype

The current experimental prototype compares multiple open-weight language models and investigates:

- AI inference performance
- GPU power use
- estimated energy consumption
- estimated water consumption
- differences between AI models
- the relationship between response quality and resource use

The current public evaluation includes **Gemma, Phi, Qwen and Llama**.

## Reproducible Evaluation

The current public SustainAI evaluation compares four open-weight language models across the same 654 evaluation cases per model, producing **2,616 inference runs** in total.

The evaluation examines task performance alongside estimated environmental measures, including:

- estimated water use per inference
- total estimated water use
- water use per correct response
- differences between correct and incorrect responses
- accuracy, precision, recall, F1 and specificity

The results illustrate why environmental efficiency should not be evaluated independently of model usefulness. A model can appear efficient or accurate under one metric while performing poorly on the task that matters.

Model-level summaries are available in the [`results`](results/) directory:

- [`sustainai_model_summary.csv`](results/sustainai_model_summary.csv)
- [`correct_vs_incorrect_comparison.csv`](results/correct_vs_incorrect_comparison.csv)
### Relationship to the Preprint

The accompanying SustainAI preprint reports the broader study with five models across 3,270 inference runs. This public repository currently provides a reproducible evaluation for four of those models across 654 common evaluation cases per model (2,616 inference runs).

The fifth model in the broader study, Gemma-2-9B-IT, was evaluated using 4-bit NF4 quantisation and is not currently included in the public reproduction. Results from the public reproduction and the broader preprint should therefore be interpreted within their respective experimental settings.

## Environmental Measurement

The current prototype measures inference time and samples GPU power consumption during model execution.

Energy and water impacts are then estimated using explicitly stated modelling assumptions.

Current reference assumptions include:

- **Physical water-use reference:** 1.8 L/kWh

These values are modelling assumptions and should not be interpreted as direct measurements of data-centre water consumption. The current implementation also does not apply an arbitrary environmental penalty to incorrect responses. Instead, correct and incorrect outputs are compared empirically.

## What SustainAI Adds

SustainAI treats environmental accountability as more than raw water consumption.

The framework brings together:

- inference-level energy and physical-water estimation
- regional water-stress context
- reliability-aware measures such as water per correct answer
- comparison of environmental cost for correct and incorrect responses
- capacity-aware water-conscious routing
- user-facing environmental transparency
- human-centred and community-responsive design

The aim is to move AI water accountability beyond infrastructure-level optimisation towards information and tools that researchers, organisations, developers and everyday AI users can understand and act on.

## Water-Aware Routing

The broader SustainAI framework evaluates routing across nine real-world AI data-centre locations used as simulated regional scenarios.

Inference is not physically executed at these nine locations. Regional location affects the stress-adjusted environmental impact through geographic water-stress information.

The framework compares:

- round-robin routing
- lowest-water-stress routing
- SustainAI routing with a 30% rolling capacity constraint

This allows SustainAI to examine the trade-off between reducing water stress and avoiding concentration of AI workloads in a single location.

## Evaluation Dataset

The current misinformation-classification experiment uses the **MentalMisinfo** dataset introduced by Nguyen et al. (2025).

The dataset is not redistributed through this repository. Instructions and citation details are provided in the [`data`](data/) directory.

### Dataset Reference

V. C. Nguyen, M. Jain, A. Chauhan, H. J. Soled, S. A. Lesmes, Z. Li, M. L. Birnbaum, S. X. Tang, S. Kumar, and M. De Choudhury, “Supporters and Skeptics: LLM-Based Analysis of Engagement with Mental Health (Mis)Information Content on Video-Sharing Platforms,” *Proceedings of the International AAAI Conference on Web and Social Media (ICWSM)*, vol. 19, 2025, pp. 1329–1345.

**DOI:** [10.1609/icwsm.v19i1.35875](https://doi.org/10.1609/icwsm.v19i1.35875)

## Project Status

SustainAI is currently an **early-stage research prototype**.

The longer-term goal is to develop open infrastructure that can help researchers, developers, organisations and AI users better understand and act on the environmental implications of AI use.

## Related Research

SustainAI builds on research into the environmental impacts of AI inference and the development of water-aware approaches to environmentally accountable AI.

**Preprint:** *Beyond the Last Truffula Tree: SustainAI - A Water-Aware, Closed-Loop Framework for Environmentally Accountable AI*

[Read the preprint on arXiv](https://arxiv.org/pdf/2609.30747)

## Citation

If you use or build on SustainAI, please cite the related preprint:

> *Beyond the Last Truffula Tree: SustainAI - A Water-Aware, Closed-Loop Framework for Environmentally Accountable AI.* arXiv preprint, 2026. [https://arxiv.org/pdf/2609.30747](https://arxiv.org/pdf/2609.30747)

## Research Lead

**Dr Farnaz Farid**  
Western Sydney University
