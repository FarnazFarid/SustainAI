# SustainAI

## Open Infrastructure for Environmentally Accountable AI

**SustainAI** is a research project exploring how the environmental impact of generative AI, particularly energy and water use during AI inference, can be made more visible, measurable and actionable.

## Current Prototype

The current experimental prototype compares multiple open language models and investigates:

- AI inference performance
- GPU power use
- estimated energy consumption
- estimated water consumption
- differences between AI models
- the relationship between response quality and resource use

The current experiments include model families such as **Gemma, Phi, Qwen and Llama**.

## Environmental Measurement

The current prototype measures inference time and samples GPU power consumption during model execution.

Energy and water impacts are then estimated using explicitly stated modelling assumptions.

Current reference assumptions include:

- **PUE:** 1.2
- **Physical water-use reference:** 1.8 L/kWh

These values are modelling assumptions and should not be interpreted as direct measurements of data-centre water consumption.

## Evaluation Dataset

The current misinformation-classification experiment uses the **MentalMisinfo** dataset introduced by Nguyen et al. (2025).

The dataset is not redistributed through this repository.

### Dataset Reference

V. C. Nguyen, M. Jain, A. Chauhan, H. J. Soled, S. A. Lesmes, Z. Li, M. L. Birnbaum, S. X. Tang, S. Kumar, and M. De Choudhury, “Supporters and Skeptics: LLM-Based Analysis of Engagement with Mental Health (Mis)Information Content on Video-Sharing Platforms,” *Proceedings of the International AAAI Conference on Web and Social Media (ICWSM)*, vol. 19, 2025, pp. 1329–1345.

**DOI:** [10.1609/icwsm.v19i1.35875](https://doi.org/10.1609/icwsm.v19i1.35875)

## Project Status

SustainAI is currently an **early-stage research prototype**.

The longer-term goal is to develop open infrastructure that can help researchers, developers, organisations and AI users better understand and act on the environmental implications of AI use.

## Related Research

SustainAI builds on our research into the environmental impacts of AI inference and the development of water-aware approaches to environmentally accountable AI.

**Preprint:** *Beyond the Last Truffula Tree: SustainAI - A Water-Aware, Closed-Loop Framework for Environmentally Accountable AI*

[Read the preprint on arXiv](https://arxiv.org/pdf/2609.30747)

## Citation

If you use or build on SustainAI, please cite our related preprint:

> *Beyond the Last Truffula Tree: SustainAI - A Water-Aware, Closed-Loop Framework for Environmentally Accountable AI.* arXiv preprint, 2026. [https://arxiv.org/pdf/2609.30747](https://arxiv.org/pdf/2609.30747)

## Research Lead

**Dr Farnaz Farid**  
Western Sydney University
