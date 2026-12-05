# Scene-graph self-assessment

Can an open-vocabulary scene graph identify its own incorrect objects using signals available at inference time?

This study analyses a LEXI-SG run on TartanGround P0000: 295 RGB frames at stride 2, yielding 106 scene-graph objects. The ground-truth labels were obtained by projecting the dataset's semantic labels through each object's observation masks. The object table and class-vote records are supplied, so the statistical analysis can be repeated without rerunning the upstream scene-graph model.

## Protocol

[PREREGISTRATION.md](PREREGISTRATION.md) fixes the hypotheses, score directions and decision thresholds. The original LEXI-SG run and its ground-truth scoring predated this preregistration. The two failure labels are:

- E1: the documented mapping of the predicted object class disagrees with the dominant ground-truth class.
- E2: the dominant ground-truth class occupies less than half of the masked pixels.

Seven signals are compared, including vote agreement, vote count, observation count, track span and point count. AUROC uses the declared score direction (higher means more likely to fail). Confidence intervals use a 2,000-replicate object bootstrap.

## Results

![Recorded failure-detection AUROC and 95% bootstrap intervals](results/auroc.svg)

The table is derived from [results/results.json](results/results.json), not from a new scene-graph inference run.

| Endpoint | Failures / objects | Best declared signal | AUROC [95% CI] | Verdict |
|---|---:|---|---|---|
| Incorrect label (E1) | 90 / 106 | vote agreement | 0.567 [0.420, 0.690] | H1 refuted |
| Impure segment (E2) | 3 / 106 | observation count | 0.681 [0.514, 0.867] | H2 refuted |

Neither full-sample endpoint satisfies the preregistered AUROC threshold of 0.70 with a lower confidence bound above 0.5. H3 passes: vote agreement is the best E1 signal in the full sample. Excluding single-observation objects is a reported subgroup, not a replacement for the full-sample result.

The impure-segment endpoint has only three failures. Objects originate from one recording and may share frames; the object bootstrap does not account for all inter-object or sequence-level dependencies. These results establish neither cross-dataset generalization nor a calibrated object confidence estimator.

## Reproduce the analysis

From the repository root, with Python 3.9 or later:

```sh
python verify_results.py
python -m unittest discover -s tests -v
python render_results.py --check
```

The independent verifier uses only the standard library. It checks the correspondence between object identifiers, subset sizes, failure counts and all 28 saved AUROC point estimates (three-decimal rounding). It does not recompute confidence intervals. The figure is generated from the saved full-sample results; `python render_results.py` regenerates it, and `--check` detects any mismatch.

To reproduce the original bootstrap analysis, install NumPy in an isolated environment, then run `python analyse.py` from the repository root. That script uses seed 0 and overwrites `results/results.json`; run it in a separate checkout if preserving the recorded output. The original NumPy version was not recorded.

| File | Purpose |
|---|---|
| data/per_object.csv | Object-level labels and track statistics |
| data/lexi_sg_objects.json | Model-produced object and class-vote records |
| data/confusion_documented_mapping.csv | Fixed tag-to-class mapping |
| analyse.py | Original preregistered analysis |
| verify_results.py | Independent point-estimate verification |
| results/results.json | Recorded analysis output |

Upstream model: [LEXI-SG, arXiv:2605.13741](https://arxiv.org/abs/2605.13741). Related evaluations: [robot-state-estimation-studies](https://github.com/Armanasq/robot-state-estimation-studies). Model, dataset and code redistribution terms must be considered separately; no standalone licence is currently supplied.

## Author and maintainer

**Arman Asgharpoor Golroudbari**

[ORCID](https://orcid.org/0000-0001-6271-4533) · [Google Scholar](https://scholar.google.com/citations?user=IlAgF9UAAAAJ) · [Academic website](https://armanasq.github.io/) · [GitHub](https://github.com/Armanasq) · [Academic email](mailto:A.Asgharpoor@ut.ac.ir)

## Citation

Cite this repository for the independent evaluation and released analysis. Cite LEXI-SG and TartanGround separately when using their methods or data. Machine-readable citation metadata: [CITATION.cff](CITATION.cff).

```bibtex
@misc{asgharpoor2026scenegraph,
  author = {Asgharpoor Golroudbari, Arman},
  title = {{Scene-Graph Self-Assessment: Evaluating Inference-Time Signals for Object-Level Failure Detection}},
  year = {2026},
  url = {https://github.com/Armanasq/scene-graph-self-assessment},
  note = {Research repository; specify the revision used}
}
```
