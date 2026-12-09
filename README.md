# SustainAI

## Open Infrastructure for Environmentally Accountable AI

**SustainAI** is a research project exploring how the environmental
impact of generative AI, particularly energy and water use during
AI inference, can be made more visible, measurable and actionable.

The project aims to help researchers, developers, organisations and
communities better understand the environmental costs of AI and
make more informed decisions about its use.

## Run SustainAI in Google Colab

SustainAI provides two experimental notebooks.

### Original Manuscript Experiment

This notebook contains the original five-model evaluation,
including Gemma 9B with 4-bit NF4 quantisation.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/FarnazFarid/SustainAI/blob/main/code/original_experiment.ipynb)


### Revised Five-Model Experiment

This notebook contains the subsequent five-model evaluation
using updated experimental configurations.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/FarnazFarid/SustainAI/blob/main/code/revised_five_model_experiment.ipynb)

### Experimental Code

- [Original manuscript experiment](code/original_experiment.ipynb)
- [Original water and routing analysis](code/water_routing_analysis.py)
- [Revised five-model experiment](code/revised_five_model_experiment.ipynb)

The original and revised experiments are preserved separately
because they use different configurations and should not be
treated as directly interchangeable.

## Current Prototype

The current experimental prototype compares five open-weight
language models:

1. Gemma 2 2B
2. Gemma 2 9B
3. Phi-3 Mini
4. Qwen 2.5 3B
5. Llama 3.2 3B

The research investigates:

- AI inference performance
- GPU power use
- Estimated energy consumption
- Estimated water consumption
- Differences between AI models
- Relationships between response quality and resource use
- Regional water-stress implications
- Water-aware routing strategies

## Reproducible Evaluation

SustainAI evaluates five language models using 654
mental-health misinformation cases per model.

Each complete five-model evaluation therefore contains
3,270 inference records.

The evaluation examines:

- Classification accuracy
- Precision, recall, F1 and specificity
- Estimated GPU energy consumption
- Estimated water use per inference
- Total estimated water consumption
- Water use per correct response
- Differences between correct and incorrect responses

These measures help examine environmental efficiency
alongside model usefulness.

A model may appear efficient under one measure while
performing poorly on the classification task.

### Original Manuscript Experiments

The original experiments underpin the SustainAI research manuscript.

Four models used FP16/BF16 precision, while Gemma 2 9B
was evaluated separately using 4-bit NF4 quantisation.

The original analysis includes:

- Model performance evaluation
- GPU energy estimation
- Estimated physical water consumption
- Regional water-stress analysis
- Statistical comparisons of correct and incorrect responses
- Offline water-aware routing simulations

**Original results:**

[View original experimental results](results/original/)

[View original data dictionary](results/original/data_dictionary.md)

**Original code:**

[Original experiment notebook](code/original_experiment.ipynb)

[Water and routing analysis](code/water_routing_analysis.py)

### Revised Experiments

The revised evaluation uses updated model configurations
and environmental estimation assumptions.

In particular, Gemma 2 9B uses FP16/BF16 rather than
the original 4-bit NF4 configuration.

The revised results include:

- Individual model summaries
- Combined five-model performance results
- Estimated energy and water consumption
- Correct-versus-incorrect environmental comparisons

The revised Gemma 9B model summary contains 654 evaluations.
However, its available correct-versus-incorrect comparison
is based on a separate 30-case pilot.

**Revised results:**

[View revised experimental results](results/revised/)

**Revised code:**

[Revised five-model notebook](code/revised_five_model_experiment.ipynb)

### Reproducibility Note

The original manuscript results should be examined using
the original experimental notebook, inference records and
water-routing analysis script.

The revised experiment represents subsequent methodological
development.

The two experimental configurations should not be used
interchangeably to reproduce manuscript tables or figures.

## Environmental Measurement

The SustainAI experiments measure inference duration and
sample GPU power immediately before and after model generation.

GPU energy consumption is approximated using these two
power readings and the inference duration.

Water consumption is then estimated using reference assumptions.

The revised experiment uses the following modelling assumptions:

- **Physical water-use reference:** 1.8 L/kWh
- **PUE assumption:** 1.2

Estimated GPU energy is multiplied by the assumed PUE and water-use reference factor to calculate modelled water consumption.

These values are illustrative assumptions, not direct measurements of data-centre energy or water consumption.

The original manuscript analysis uses its separately
documented water-estimation methodology.

These calculations provide modelled estimates rather than
direct measurements of data-centre water consumption.

The estimates do not capture all infrastructure components,
including CPU, memory, networking and embodied impacts.

The original analysis also examines whether incorrect
responses consume more resources rather than assuming
a fixed environmental penalty for incorrect predictions.

## What SustainAI Adds

SustainAI treats environmental accountability as more
than raw water consumption.

The research brings together:

- Inference-level energy and physical-water estimation
- Regional water-stress context
- Reliability-aware measures such as water per correct answer
- Comparisons of environmental costs for correct and incorrect responses
- Capacity-aware water-conscious routing
- User-facing environmental transparency
- Human-centred and community-responsive design

The aim is to move AI water accountability beyond
infrastructure-level optimisation towards information
and tools that researchers, organisations, developers
and everyday AI users can understand and act on.

## Water-Aware Routing

The original SustainAI analysis evaluates routing across
nine modelled data-centre locations.

Inference was not physically executed at these locations.

Instead, the analysis uses previously recorded inference
energy values and applies regional water-stress assumptions
to compare routing strategies.

The analysis considers:

- Round-robin routing
- Lowest-water-stress routing
- SustainAI routing with a rolling capacity constraint
- SustainAI routing without feedback

The original implementation uses a rolling 50-request
window and a maximum of 15 requests per location
within that window.

This allows SustainAI to investigate the trade-off between
reducing modelled water-stress impact and avoiding excessive
workload concentration at one location.

The routing results are from offline simulations.
They do not demonstrate measured water savings from
real-world data-centre deployments.

The regional water-stress values are modelling inputs,
and their geographic provenance requires independent verification.

## Evaluation Dataset

The misinformation-classification experiment uses the
**MentalMisinfo** dataset introduced by Nguyen et al. (2025).

The dataset is not redistributed through this repository.

Instructions and citation details are available in the
data/.

### Dataset Reference

V. C. Nguyen, M. Jain, A. Chauhan, H. J. Soled,
S. A. Lesmes, Z. Li, M. L. Birnbaum, S. X. Tang,
S. Kumar, and M. De Choudhury,

"Supporters and Skeptics: LLM-Based Analysis of Engagement
with Mental Health (Mis)Information Content on
Video-Sharing Platforms,"

*Proceedings of the International AAAI Conference on
Web and Social Media (ICWSM)*, vol. 19, 2025,
pp. 1329–1345.

DOI: https://doi.org/10.1609/icwsm.v19i1.35875

## Project Status

SustainAI is currently an **early-stage research prototype**.

The repository provides experimental code, model results
and analysis methods.

The broader goal is to develop open infrastructure that
helps researchers, developers, organisations and AI users
understand the environmental implications of AI use.

The project has not yet demonstrated external deployment
of its water-aware routing framework.

## Related Research

SustainAI builds on research into the environmental impacts
of AI inference and the development of water-aware approaches
to environmentally accountable AI.

**Preprint:**

*Beyond the Last Truffula Tree: SustainAI - A Water-Aware,
Closed-Loop Framework for Environmentally Accountable AI*

[Read the preprint on arXiv](https://arxiv.org/pdf/2609.30747)

## Citation

If you use or build on SustainAI, please cite the related preprint:

> *Beyond the Last Truffula Tree: SustainAI - A Water-Aware,
> Closed-Loop Framework for Environmentally Accountable AI.*
> arXiv preprint, 2026.
>
> https://arxiv.org/pdf/2609.30747

## Research Team and Contact

**Dr Farnaz Farid**  
Research Lead  
Western Sydney University  
Email: farnaz.farid@westernsydney.edu.au

**Tashfia Towkee**  
Research Contributor  
Western Sydney University  
Email: 22223759@student.westernsydney.edu.au

For questions about SustainAI, its experimental methods, results or potential research collaborations, please contact the research team.
