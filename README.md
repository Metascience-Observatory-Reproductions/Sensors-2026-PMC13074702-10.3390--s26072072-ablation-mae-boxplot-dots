# Reproducing data in "An Uncertainty-Aware Temporal Transformer for Probabilistic Interval Modeling in Wind Power Forecasting" with a random number generator

**Summary**

- All 180 dots of the box plot in Figure 6 (PDF page 20; MAE of six ablation configurations, 30 dots each) have both coordinates equal to NumPy `np.random.seed(42)` output: 180 MAE values (y axis) and 180 horizontal positions (x axis), 360 of 360 coordinates.
- Recipe: `np.random.normal(mean, 0.0015, 30)` for each box in turn, then `np.random.uniform(-0.1, 0.1, 30)` for each box's horizontal jitter. The six `mean` constants (0.089, 0.097, 0.094, 0.091, 0.093, 0.095) are the "MAE" means printed in Table 5.
- The caption says "each configuration was evaluated across 5 independent runs using varying random seeds"; the figure shows 30 dots per box, and the paper does not say how they were obtained or that they were generated.
- The boxes, medians and whiskers drawn in the figure are the statistics of these same 30 dots per box.

## Paper

Shengshun Sun, Meitong Chen, Mafangzhou Mo, Xu Yan, Ziyu Xiong, Yang Hu, Yan Zhan. "An Uncertainty-Aware Temporal Transformer for Probabilistic Interval Modeling in Wind Power Forecasting". *Sensors* 2026, 26(7), 2072.
DOI: [10.3390/s26072072](https://doi.org/10.3390/s26072072). Europe PMC: [PMC13074702](https://europepmc.org/article/PMC/PMC13074702).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Figure 6 (page 20) is a box plot with six ablation configurations on the horizontal axis and "MAE (Mean Absolute Error)" (0.085 to 0.115) on the vertical axis. Each box carries 30 coloured dots. Table 5 ("Ablation study on key components of the proposed framework") lists MAE as mean ± SD for these configurations (`table5_ablation.csv`). What the paper says:

- Figure 6 caption: "The box plot illustrates the distribution of MAE across different model configurations in the ablation study. To ensure statistical robustness, each configuration was evaluated across 5 independent runs using varying random seeds. The p-values were computed using a paired t-test comparing each ablated variant against the full model, with asterisks denoting the significance levels (** p<0.01, *** p<0.001)."
- Table 5 caption: "Results are presented as mean ± standard deviation over five independent runs."
- 3.3 Ablation Study on Key Components: "To ensure statistical robustness, all configurations were evaluated across five independent runs using varying random seeds."
- 2.4.1 Hardware and Software Platform: "all experiments, including the overall performance comparisons, ablation studies, and the graphical statistical analyses, were repeated over 5 independent runs using a predefined sequence of random seeds (42, 43, 44, 45, and 46)." and "This unified approach ensures that all reported metrics, including the mean, standard deviation, and significance levels, are derived from the same statistical base."
- Data availability: "The data presented in this study are available on request from the corresponding author."

The seeds named in 2.4.1 are the training seeds of the five runs; the paper does not say what the 30 dots of a box are, that they were generated, or that any seed was used to draw them. Its sentences mentioning simulation or randomness concern data augmentation, the ban on random shuffling before the split, and the 500 observations sampled for Figure 4; none refers to Figure 6.

## Finding

The complete program (Python, as the paper says the work was done in Python):

```python
import numpy as np

np.random.seed(42)
configs = ["Full model", "w/o probability-driven attention", "w/o multi-scale period modeling",
           "w/o quantile prediction head", "w/o time-slice GCN", "w/o channel-correlation GCN"]
table5_mae_mean = [0.089, 0.097, 0.094, 0.091, 0.093, 0.095]   # Table 5, MAE column, one per box

# y axis: 30 normal draws per box, in box order (draws 0-179)
mae = [np.random.normal(m, 0.0015, 30) for m in table5_mae_mean]
# x axis: the draws that follow, uniform jitter around the box position k
x_position = [k + np.random.uniform(-0.1, 0.1, 30) for k in range(6)]

for name, y, x in zip(configs, mae, x_position):
    print(name, y[:2].round(6), x[:2].round(4))
```

- **MAE axis (vertical):** the 180 normal draws 0-179, 30 per box in the box order of the figure. Every box uses the same standard deviation, 0.0015, and its Table 5 mean as location (least-squares fit of the plotted dots: means 0.0890000 ... 0.0950000, SD 0.0015000 in each box, `checks.py` item 2).
- **Horizontal axis:** the 180 uniform draws that follow the normals, between -0.1 and 0.1 around the box position. It is plot jitter, reproduced too, and it continues the same stream (item 7).
- **Derived values:** none. The boxes, medians and whiskers are the statistics of the dots (item 5). The paired t-tests (item 6) are not reproduced by it.
- The paper does not say these values were simulated.
- `replay.py` reads the dots from `Sensors-2026-PMC13074702-10.3390--s26072072-ablation-mae-boxplot-dots.csv` (extracted from the article PDF by `extract_figure_points.py`), regenerates them with NumPy and compares. It prints:

`180 of 180 dots reproduced (MAE and jitter position, tolerance 0.001 pt)`

A dot's position is a PDF coordinate stored as a 32-bit float, so the figure carries no printed rounding step. The tolerance is 0.001 pt (2e-7 MAE units, 2e-5 box units); the largest differences found are 2.8e-08 MAE units (0.00016 pt) and 2.1e-06 box units; `compare.csv` lists all 180 dots.

## Published vs generated values

First and last dot of each box; the other dots are in `compare.csv`. "draw" is the draw number in the normal stream (MAE) and, counting separately, the position in the uniform stream that follows (x position).

<table>
<tr><th rowspan="2">Model configuration</th><th rowspan="2">dot</th><th rowspan="2">draw</th><th colspan="2">MAE (y axis)</th><th colspan="2">x position (box units)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>Full model</td><td>1</td><td>0</td><td>0.089745</td><td>0.089745</td><td>-0.0610</td><td>-0.0610</td></tr>
<tr><td>Full model</td><td>30</td><td>29</td><td>0.088562</td><td>0.088562</td><td>0.0037</td><td>0.0037</td></tr>
<tr><td colspan="7" align="center">&vellip;</td></tr>
<tr><td>w/o probability-driven attention</td><td>1</td><td>30</td><td>0.096097</td><td>0.096097</td><td>1.0755</td><td>1.0755</td></tr>
<tr><td>w/o probability-driven attention</td><td>30</td><td>59</td><td>0.098463</td><td>0.098463</td><td>0.9720</td><td>0.9720</td></tr>
<tr><td colspan="7" align="center">&vellip;</td></tr>
<tr><td>w/o multi-scale period modeling</td><td>1</td><td>60</td><td>0.093281</td><td>0.093281</td><td>1.9254</td><td>1.9254</td></tr>
<tr><td>w/o multi-scale period modeling</td><td>30</td><td>89</td><td>0.094770</td><td>0.094770</td><td>1.9560</td><td>1.9560</td></tr>
<tr><td colspan="7" align="center">&vellip;</td></tr>
<tr><td>w/o quantile prediction head</td><td>1</td><td>90</td><td>0.091146</td><td>0.091146</td><td>3.0910</td><td>3.0910</td></tr>
<tr><td>w/o quantile prediction head</td><td>30</td><td>119</td><td>0.092128</td><td>0.092128</td><td>2.9326</td><td>2.9326</td></tr>
<tr><td colspan="7" align="center">&vellip;</td></tr>
<tr><td>w/o time-slice GCN</td><td>1</td><td>120</td><td>0.094187</td><td>0.094187</td><td>3.9141</td><td>3.9141</td></tr>
<tr><td>w/o time-slice GCN</td><td>30</td><td>149</td><td>0.093445</td><td>0.093445</td><td>4.0755</td><td>4.0755</td></tr>
<tr><td colspan="7" align="center">&vellip;</td></tr>
<tr><td>w/o channel-correlation GCN</td><td>1</td><td>150</td><td>0.095376</td><td>0.095376</td><td>5.0470</td><td>5.0470</td></tr>
<tr><td>w/o channel-correlation GCN</td><td>30</td><td>179</td><td>0.099080</td><td>0.099080</td><td>5.0147</td><td>5.0147</td></tr>
</table>

## Figure overlays

Red ring: published dot the generator reproduces; black `+`: the generated value; grey ring: published dot not reproduced (none).

![Figure 6: 180 of 180 points reproduced](overlays/figure_6_overlay.png)

Figure 6 of Sun et al. 2026 (CC BY 4.0), with markers added.

![Figure 6, box 2 close-up](overlays/figure_6_zoom_box2.png)

Figure 6 of Sun et al. 2026 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. There are 30 dots per box (180 in all), against the 5 independent runs per configuration that the caption and Table 5 describe.
2. Each box's dots equal its Table 5 MAE mean plus 0.0015 times consecutive seed-42 standard normals; the fitted constants are round (0.0890000, 0.0970000, 0.0940000, 0.0910000, 0.0930000, 0.0950000; SD 0.0015000).
3. Control: of seeds 0-999 used with the same constants, only seed 42 reproduces the dots.
4. The sample means of the 30 dots (0.08872, 0.09682, 0.09402, 0.09097, 0.09286, 0.09542) round to the Table 5 means. Their sample SDs (0.00135 to 0.00154) are smaller than the SDs printed in Table 5 (0.002, 0.003, 0.003, 0.002, 0.003, 0.003).
5. The drawn boxes (Q1, median, Q3) and whisker ends equal the quartiles and the 1.5 × IQR whisker ends of the 30 dots; largest difference 2.6e-08 MAE units (0.0002 pt). The figure is therefore plotted from these dots.
6. Paired t-tests of each box against the Full model on the 30 dots (dot order as pairs) give p between 1e-20 and 4.5e-06, all below 0.001. The figure prints *** for four brackets and ** for the Full model vs "w/o quantile prediction head" bracket (p = 4.5e-06 here).
7. The 180 horizontal offsets equal `uniform(-0.1, 0.1)` drawn immediately after the 180 normals (largest difference 2.1e-06); the same draws taken from a fresh seed-42 stream differ by up to 0.18.

## Technical notes

- Stream: NumPy's legacy `RandomState` (the global `np.random` functions), seed 42. `normal` uses the polar method, which consumes pairs of uniform doubles with rejection; 180 is even, so no cached normal is left, and the uniform draws that follow come straight after the 180th normal. The screen names the first stream `numpy_legacy:normal:even`, stream positions 0-179, and estimated the chance of such a match at about 10^-75.
- The screen's own replay kit reports "1 of 172 claimed values reproduced" for this figure: its tolerance (1e-8 in page units) is finer than the 32-bit PDF coordinates allow, and it lists 8 further dots as held at a bound. Its table above is in PDF page units (pt: MAE = 0.200728 - 0.000173071 × y_pt), which is why its constants are not round; the round constants are the MAE ones in the program above. `replay.py` here uses 0.001 pt and compares all 180 dots.
- Axis calibration: the seven y tick marks (0.085 to 0.115, largest residual 4.5e-09) and the six x tick marks (57.52 pt per box).

## Not explained

- How the 30 dots per box entered the figure; the paper describes 5 runs and does not say what the 30 dots are.
- Why every box has the same spread (SD 0.0015) when Table 5 prints SDs of 0.002 to 0.003, and why the box means equal the Table 5 means.
- The paired t-test stars: the dots give p < 0.001 for all five comparisons, but the figure prints ** for one. The paper does not say which values the tests used, so they may come from the 5 runs.
- Table 5's other rows, Tables 3, 4, 6 and 7 and the other figures were not compared with any generator here.

## Open checks

- Whether an earlier version (preprint, thesis, conference paper) of this work exists was not searched.
- The per-run results are not available (data "on request"), so the dots cannot be compared with any original results.
- Figures 4 and 5 were not tested against NumPy streams beyond what the screen reported (nothing).

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, PDF figures, 2026-11-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Related reproductions

- [`Sensors-2026-PMC12846129-10.3390--s26020737-tumor-grading-violin-dots`](https://github.com/Metascience-Observatory-Reproductions/Sensors-2026-PMC12846129-10.3390--s26020737-tumor-grading-violin-dots): Linfeng Xie, Shanhe Xiao, Bihong Ming, Zhe Xiang, Zibo Rui, Xinyi Liu, Yan Zhan. "A Sensor-Oriented Multimodal Medical Data Acquisition and Modeling Framework for Tumor Grading and Treatment Response Analysis". *Sensors* 2026, 26(2), 737. Shared author: Yan Zhan (Peking University National School of Development; Tsinghua University Artificial Intelligence Research Institute, in both papers). Also a seed-42 NumPy match in plotted dots, with dot means equal to table values.
- [`Sensors-2026-PMC13363717-10.3390--s26134234-figure4-regression-scatter`](https://github.com/Metascience-Observatory-Reproductions/Sensors-2026-PMC13363717-10.3390--s26134234-figure4-regression-scatter): Yufei Li, Junxian Zhao, Yi Wei, Xichen Wang, Yaqing Yang, Yang Yang, Yan Zhan. "A Multisource Hardware Sensing Signal Fusion Network for Robust State Prediction and Anomaly Perception". *Sensors* 2026, 26(13), 4234. Shared author: Yan Zhan (same two affiliations). Also a seed-42 NumPy match in a plotted figure.
- Related flagged paper (no reproduction repo yet): Lei Shi, Zhiyuan Chen, Chengze Li, Yang Hu, Xintong Wang, Haibo Wang, Yihong Song. "An AI-Driven Dual-Spectral Vision–Language Sensing Framework for Intelligent Agricultural Phenotyping". *Sensors* 2026, 26(7), 2045; shared author name: Yang Hu (affiliation China Agricultural University, Beijing, in both; a common name, so not certain). Also a seed-42 NumPy normal match in a plotted figure.
- Related flagged paper (no reproduction repo yet): Shujin Zhang, Zhuochen Liu, Kai Sun, Yueyang Wang, Xiaohan Hu, Zhonghao Zhang, Yan Zhan. "Artificial Intelligence-Driven Sensing Framework with Multimodal Sensor Importance Learning for Smart Energy Systems". *Sensors* 2026, 26(9), 2791; shared author: Yan Zhan (same two affiliations).

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13074702.1/PMC13074702.1.pdf [page 20], y 'p20-fam0' | `np.random.seed(42)`, then `645.5619772885657 + -8.667003959746134 * np.random.standard_normal(30)` | — | 0–29 | 1 of 29 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13074702.1/PMC13074702.1.pdf [page 20], y 'p20-fam0' | `np.random.seed(42)`, then `599.3379673746949 + -8.666972725740239 * np.random.standard_normal(60)` | — | 30–59 | 0 of 29 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13074702.1/PMC13074702.1.pdf [page 20], y 'p20-fam0' | `np.random.seed(42)`, then `616.6719279238307 + -8.666981182110048 * np.random.standard_normal(90)` | — | 60–89 | 0 of 28 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13074702.1/PMC13074702.1.pdf [page 20], y 'p20-fam0' | `np.random.seed(42)`, then `634.0059417922247 + -8.667000076447497 * np.random.standard_normal(120)` | — | 90–119 | 0 of 28 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13074702.1/PMC13074702.1.pdf [page 20], y 'p20-fam0' | `np.random.seed(42)`, then `622.4498802665581 + -8.666976767232102 * np.random.standard_normal(150)` | — | 120–149 | 0 of 28 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13074702.1/PMC13074702.1.pdf [page 20], y 'p20-fam0' | `np.random.seed(42)`, then `610.8939850240354 + -8.666976874804767 * np.random.standard_normal(180)` | — | 150–179 | 0 of 30 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Sensors-2026-PMC13074702-10.3390--s26072072-ablation-mae-boxplot-dots.csv` | the 180 dots read from the PDF: page position, box position, MAE |
| `axes.csv` | axis ticks, box quartiles, medians, whisker ends and significance brackets read from the PDF |
| `table5_ablation.csv`, `transcribe_table5.py` | Table 5 transcribed from the article XML (`sources/`) |
| `extract_figure_points.py` | reads the dots, axes and boxes from `sources/10.3390--s26072072.pdf` (PyMuPDF) |
| `replay.py` | regenerates the 180 dots (NumPy only), writes `compare.csv`, exits non-zero on any mismatch |
| `compare.csv` | published, generated and difference for every dot, both axes |
| `checks.py` | the supporting observations above |
| `make_overlays.py`, `overlays/` | the overlay images |
| `requirements.txt` | numpy, scipy, pymupdf, matplotlib |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python extract_figure_points.py   # needs the open-access article PDF in sources/
python replay.py
python checks.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "This research was funded by National Natural Science Foundation of China grant number 61202479."
