# What is already known?

The broad distinction is established. The earlier Orca Lab result compared a three-site probe on two labels to a background intervention on seven different labels. Those numbers do not by themselves demonstrate a general relationship between site information and robustness.

* [Elazar et al., Amnesic Probing](https://aclanthology.org/2021.tacl-1.10/) distinguish information accessible in a representation from information used to make a prediction. Their intervention operates on NLP representations. Here we change the input waveform and keep the reference calls fixed.
* [Kumar et al., Probing Classifiers are Unreliable for Concept Removal and Detection](https://papers.nips.cc/paper_files/paper/2022/file/725f5e8036cc08adeba4a7c3bcbc6f2c-Paper-Conference.pdf) describe failures of concept probes and adversarial removal. A weak site probe cannot certify invariance.
* [An empirical analysis of information encoded in disentangled neural speaker representations](https://arxiv.org/abs/2002.03520) compares recoverability of nuisance factors with speaker verification in challenging acoustic conditions. The idea of measuring both properties has direct audio precedents.
* [Stowell et al., 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6505557/) test background-only classification, perturb recordings with other backgrounds and assess augmentation in animal identification. [BIRB](https://arxiv.org/abs/2312.07439) evaluates retrieval under distribution shifts in bioacoustics.

A targeted search did not establish priority for a particular orca benchmark. We can contribute a reproducible comparison of original-site decoding, added-background decoding and call retrieval on matched excerpts. Those three measures answer different questions. The specific result needs independent replication before generalization. The training algorithm is a small [SimCLR-style](https://proceedings.mlr.press/v119/chen20j.html) baseline.
