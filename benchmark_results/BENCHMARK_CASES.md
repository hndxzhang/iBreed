# iBreed Published Benchmark Case Studies

This document details **how each of iBreed's three primary published rice benchmark case studies** (plus an additional real-world **4× autotetraploid potato** validation) was sourced, ingested, parameterized, executed, and numerically verified on the platform (**<http://ibreed.duckdns.org>**).

All headline numbers below are directly traceable to [`three_rice_benchmarks_summary.json`](three_rice_benchmarks_summary.json), [`tetraploid_potato_4x_audit.json`](tetraploid_potato_4x_audit.json), and [`33_models_audit.json`](33_models_audit.json). Third-party raw genotype matrices are **not** redistributed in this repository; public DOIs, step-by-step data provenance, and standalone verification plots are provided so researchers and users can independently reproduce every stage.

---

## Summary Matrix

| Case | Biological Task | Primary Reference & DOI | Cohort & Scale | iBreed Modules & Core Engines | Key Verified Outcome | Runtime |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Case 1** | Population Structure PCA & Mixed-Model GWAS | Zhao et al. (2011), *Nat. Commun.* 2: 467 (`10.1038/ncomms1467`) | Rice Diversity Panel 1: **413** lines × **36,901** SNPs (PCA); **383** phenotyped × **36,901** SNPs (GWAS; **29,166** valid after MAF ≥ 0.01) | Data Center (`02`), Genomics (`05`), Genomic Selection (`07`); SVD PCA, VanRaden **K** + 4 PCs (**Q**), REML LMM | PC1 **34.0%** / PC2 **9.9%** (paper: 34.3% / 9.8%; *r* = **1.0000** / **0.99999**); lead SNP `id1024159` (Chr1: 38.11 Mb, near *SD1* 38.38 Mb), −log₁₀(*P*) = **6.20**, *λ*<sub>GC</sub> = **0.935**, *r* vs. official *P* = **0.8451** | PCA **2.96 s**; LMM **0.30 s** |
| **Case 2** | Multi-Model Cross-Language Genomic Selection | Quesada-Traver et al. (2025), *BMC Genomics* 26: 953 (`10.1186/s12864-025-12129-0`); Data: `10.5281/zenodo.15348871` | EasyGeSe rice v3: **352** lines (`Plant_height`) / **281** lines (`Flowering_time_at_Faridpur`) × **27,232** SNPs | Data Center (`02`), Genomic Selection (`07`); 10 R/Python engines (`BayesA/B/C`, `BL`, `BRR`, `GBLUP`, `RKHS`, `RF`, `LightGBM`, `XGBoost`) | Flowering time (25 splits/model): mean *r* **0.3693–0.4274**; Plant height (5–25 splits/model): mean *r* **0.6064–0.6637** | **0.02–25.44 s** / split |
| **Case 3** | Multi-Trait QTL Interval Mapping, Gene Structure & GO/KEGG ORA | Yang et al. (2025), *Nat. Commun.* 16: 3171 (`10.1038/s41467-025-58081-1`) | **156** rice QTL intervals (6 traits) + **55,801** MSU7 gene models + GO/KEGG mappings | Data Center (`02`), Gene Discovery (`06`); `bioframe 0.7.2`, `gffutils 0.13`, `SciPy` hypergeometric ORA | **12,898 / 12,898** QTL–gene pairs exact match (**10,060** unique genes; 0 missing, 0 extra); **7/7** published candidates in `qGW10-2` & `qGL11-1` recovered; **124/124** lead-window genes indexed; **3** FDR *q* < 0.05 GO terms | Overlap **0.938 s**; GFF3 **0.203 s**; GO ORA **0.110 s** |
| **Add-on (4×)** | Autotetraploid Potato Genomic Selection | Selga et al. (2022), *Theor. Appl. Genet.* (`10.1007/s00122-022-04065-4`) | Mosslunda trial: **668 / 669** clones × **10,545** SNPs (`0–4` allele dosage) | Data Center (`02`), Germplasm (`03`), Genomic Selection (`07`); `AGHmatrix 3.0.3` 4× **G** + 5-fold CV | `TW` fold-mean *r* **0.7338–0.7515**; `TN` **0.7088–0.7275**; `ATW` **0.3803–0.4228**; `G` symmetry max error **0.0** | `G` **9.484 s**; total **68.83 s** |

---

## Case 1 — Population Structure PCA & Mixed-Model GWAS (Rice Diversity Panel 1)

### 1.1 Data Provenance & Exact Cohort
- **Reference:** Zhao, K. *et al.* Genome-wide association mapping reveals a rich genetic architecture of complex traits in *Oryza sativa*. *Nature Communications* **2**, 467 (2011). DOI: `10.1038/ncomms1467`.
- **Source Files Used:**
  - `RiceDiversity.44K.MSU6.Genotypes_PLINK.zip` → `sativas413.ped` (**413** accessions × **36,901** diploid SNP markers) for full-panel population structure PCA.
  - `RiceDiversity.44K.germplasm.csv` providing `NSFTV.ID`, published subpopulation assignments, and published `PC1`/`PC2` coordinates from Supplementary Data 1.
  - `Rice_GWAS_Delivery/` (`genotype.csv`, `phenotype.csv`, `marker_info.csv`, `marker_map.csv`, `sample_map.csv`) for the **Plant height** trait (**383** matched accessions with non-missing phenotype × **36,901** SNPs).
  - Author-released reference P-value files: `MixedModel_Pval_all.txt` and `Naive_Pval_all.txt` for direct cross-method correlation checks.
- **Subpopulation Breakdown (`n = 413`):**
  `TRJ`: **97**, `TEJ`: **96**, `IND`: **87**, `ADMIX`: **62**, `AUS`: **57**, `AROMATIC`: **14**.

### 1.2 Step-by-Step Workflow in iBreed
1. **Step 1 — Data Center Intake & Ploidy Audit (`Module 02`):** Register genotype, phenotype, and marker-map files with explicit **diploid (`2×`)** allele coding (`0/1/2` reference-allele dosage) and immutable **SHA-256** lineage digest.
2. **Step 2 — Marker QC & Missing-Call Imputation (`Module 05` / `07`):** For missing genotype calls (`0` in PLINK `.ped`), impute each marker using its non-missing column mean. Compute minor allele frequency (`MAF = min(p, 1 − p)`) and filter markers with **`MAF >= 0.01`** and non-zero variance (retaining **29,166** valid SNPs for the 383-line Plant height GWAS).
3. **Step 3 — Population Structure PCA (`Module 05`):** Center the imputed matrix (`n = 413, m = 36,901`) and compute singular value decomposition (SVD). Evaluate both raw-centered and EIGENSTRAT-scaled SVD against Zhao et al. (2011) Supplementary Data 1 (`PC1`/`PC2` variance and Pearson correlation with published sample eigenvectors).
4. **Step 4 — Naive OLS vs. Q+K Mixed-Model GWAS (`Module 05` / `07`):**
   - **Naive OLS:** Single-marker linear association test (`F`-test, `df = n − 2`) with no population/kinship correction (negative control demonstrating false-positive inflation).
   - **Q+K LMM (EMMA/P3D-style REML):** Construct the VanRaden genomic relationship matrix **`K = (M_c M_cᵀ) / (2 Σ p_j(1 − p_j))`**, extract the top **4 principal components (`Q`)** as fixed covariates alongside the intercept, optimize variance ratio **`δ = σ_e² / σ_g²`** once via bounded REML (`minimize_scalar` over `log δ ∈ [-10, 10]`), whiten `y`, `X`, and `M` by `(K + δI)^(−1/2)`, and scan all valid SNPs (`df = n − 5 − 1`).
   - Compute genomic inflation factor **`λ_GC`**, Bonferroni threshold (`−log₁₀(0.05 / 29,166) = 5.868`), and Pearson *r* of `−log₁₀(P)` against the published `MixedModel_Pval_all.txt`.

### 1.3 Verified Step-by-Step Plots & Results

#### Step 3 — Population Structure PCA (`n = 413`, `m = 36,901` SNPs)

![Case 1 Step 3: Population Structure PCA](../docs/assets/benchmarks/case1_step1_pca_structure.png)

#### Step 4 — Mixed-Model GWAS Manhattan & QQ Calibration (`n = 383`, `29,166` Valid SNPs)

![Case 1 Step 4: Q+K LMM GWAS Manhattan and QQ Plot](../docs/assets/benchmarks/case1_step2_gwas_manhattan_qq.png)

| Metric | iBreed Result | Published / Reference Benchmark | Notes |
| :--- | :---: | :---: | :--- |
| PCA sample / marker count | `413` × `36,901` | `413` (full RDP1 panel) | Exact match across all 6 subpopulations |
| PCA variance explained (`PC1` / `PC2`) | **34.0% / 9.9%** | 34.3% / 9.8% | Minor 0.1–0.3% shift from centering/imputation convention |
| Eigenvector correlation (`|r|` vs. paper `PC1` / `PC2`) | **1.00000 / 0.99999** | — | Virtually identical population geometry |
| GWAS Plant height cohort | `383` × `29,166` valid SNPs (`MAF ≥ 0.01`) | 44K panel delivery | Raw 36,901 SNPs before QC |
| REML narrow-sense heritability (*h*²) | **0.781** | High-heritability stature trait | Estimated from VanRaden `K` + 4 PCs |
| Genomic inflation (*λ*<sub>GC</sub>) | **0.935** | Well-calibrated (`≈ 1.0`) | Naive OLS max −log₁₀(*P*) = **30.28** (severe confounding) |
| Lead GWAS SNP | **`id1024159`** (Chr1: **38,111,539 bp**) | *SD1* / *OsGA20ox2* (Chr1: ~**38.38 Mb**) | **−log₁₀(*P*) = 6.20** (above Bonferroni **5.868**) |
| Correlation vs. official `MixedModel_Pval_all.txt` | ***r* = 0.8451** | — | Expected subtle difference from VanRaden `K` vs. IBS `K` |
| Runtime (PCA / Q+K LMM) | **2.96 s / 0.30 s** | — | Measured end-to-end on platform Python scientific runtime |

---

## Case 2 — Multi-Model Cross-Language Genomic Selection (EasyGeSe Rice v3)

### 2.1 Data Provenance & Exact Cohort
- **Reference:** Quesada-Traver, C. *et al.* EasyGeSe: a user-friendly and comprehensive web tool for genomic selection in breeding. *BMC Genomics* **26**, 953 (2025). DOI: `10.1186/s12864-025-12129-0`.
- **Public Dataset Archive:** Zenodo DOI `10.5281/zenodo.15348871` (`Rice_GS_EasyGeSe.zip`).
- **Traits & Dimensions:**
  - **`Plant_height`**: **352** inbred rice accessions × **27,232** SNPs.
  - **`Flowering_time_at_Faridpur`**: **281** phenotyped inbred rice accessions × **27,232** SNPs.

### 2.2 Step-by-Step Workflow in iBreed
1. **Step 1 — Data Center Intake (`Module 02`):** Ingest genotype matrix (`27,232` SNPs) and phenotype table; register SHA-256 checksums and align accession IDs strictly by intersection.
2. **Step 2 — Leak-Free Preprocessing (`Module 07`):** Perform all marker centering, scaling, and missing-value imputation strictly **inside each training fold** so test-fold distributions never leak into model fitting.
3. **Step 3 — Cross-Validation Partitioning (`Module 07`):** Adopt the **5-repeat × 5-fold (25-split)** evaluation framework using identical fold indices across models. Because Bayesian MCMC engines (`BayesA`, `BayesB`, `BayesC`, `BL`, `BRR`) take ~12–25 s per split, the exact number of evaluated splits (`n_splits`) stored in the verified cache is reported transparently for every model below (**25/25** for all 10 models on `Flowering_time_at_Faridpur`; **5, 15, or 25** splits on `Plant_height`).
4. **Step 4 — Unified 10-Engine Execution (`Module 07`):** Dispatch R and Python workers across three modeling families:
   - **Parametric (Linear / Bayesian):** `GBLUP`, `BRR`, `BL`, `BayesA`, `BayesB`, `BayesC`
   - **Semi-Parametric (Kernel):** `RKHS`
   - **Non-Parametric (Tree Ensembles):** `RF` (Random Forest), `LightGBM`, `XGBoost`
   Record out-of-fold Pearson correlation (*r*) and wall-clock runtime per split.

### 2.3 Verified Step-by-Step Plots

#### Out-of-Fold Prediction Accuracy Across 10 R/Python GS Engines

![Case 2 Step 4: Multi-Model GS Accuracy](../docs/assets/benchmarks/case2_step1_gs_accuracy.png)

#### Runtime Scaling & Per-Split Compute Profile

![Case 2 Step 4: Runtime Scaling and Per-Split Compute Profile](../docs/assets/benchmarks/case2_step2_runtime_scaling.png)

### 2.4 Verified Out-of-Fold Results — `Flowering_time_at_Faridpur` (`n = 281`, `m = 27,232`)

| Model | Family | Splits (`n`) | Mean *r* | SD *r* | Median *r* | Min–Max *r* | Avg Time / Split (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **XGBoost** | Non-parametric | 25 | **0.4274** | 0.1139 | 0.4446 | 0.2140–0.6122 | 3.53 |
| **RF** | Non-parametric | 25 | **0.3952** | 0.0956 | 0.3772 | 0.2085–0.6166 | 0.24 |
| **LightGBM** | Non-parametric | 25 | **0.3896** | 0.1055 | 0.3988 | 0.1901–0.5976 | 2.29 |
| **BRR** | Parametric | 25 | **0.3854** | 0.1125 | 0.3960 | 0.1499–0.6314 | 13.69 |
| **GBLUP** | Parametric | 25 | **0.3827** | 0.1032 | 0.3898 | 0.1618–0.6033 | 0.04 |
| **BayesB** | Parametric | 25 | **0.3807** | 0.1069 | 0.3825 | 0.1471–0.6066 | 19.56 |
| **BayesC** | Parametric | 25 | **0.3746** | 0.1057 | 0.3839 | 0.1637–0.6057 | 16.30 |
| **BL** | Parametric | 25 | **0.3743** | 0.1084 | 0.3674 | 0.1648–0.6335 | 25.44 |
| **BayesA** | Parametric | 25 | **0.3728** | 0.1102 | 0.3665 | 0.1294–0.6144 | 16.40 |
| **RKHS** | Semi-parametric | 25 | **0.3693** | 0.1046 | 0.3698 | 0.1644–0.6086 | 0.04 |

### 2.5 Verified Out-of-Fold Results — `Plant_height` (`n = 352`, `m = 27,232`)

| Model | Family | Splits (`n`) | Mean *r* | SD *r* | Median *r* | Min–Max *r* | Avg Time / Split (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **XGBoost** | Non-parametric | 15 | **0.6637** | 0.0703 | 0.6699 | 0.5281–0.7750 | 4.45 |
| **BayesB** | Parametric | 5 | **0.6537** | 0.0386 | 0.6454 | 0.6159–0.7110 | 19.05 |
| **LightGBM** | Non-parametric | 15 | **0.6484** | 0.0760 | 0.6550 | 0.5294–0.7587 | 3.02 |
| **RF** | Non-parametric | 15 | **0.6481** | 0.0664 | 0.6544 | 0.5288–0.7549 | 0.23 |
| **BayesA** | Parametric | 5 | **0.6464** | 0.0334 | 0.6476 | 0.6142–0.6978 | 15.38 |
| **BL** | Parametric | 5 | **0.6449** | 0.0395 | 0.6484 | 0.6077–0.7034 | 15.19 |
| **BRR** | Parametric | 5 | **0.6446** | 0.0375 | 0.6351 | 0.6106–0.6951 | 11.77 |
| **BayesC** | Parametric | 5 | **0.6369** | 0.0443 | 0.6449 | 0.5844–0.6937 | 15.01 |
| **GBLUP** | Parametric | 25 | **0.6261** | 0.0474 | 0.6205 | 0.5334–0.7266 | 0.02 |
| **RKHS** | Semi-parametric | 25 | **0.6064** | 0.0455 | 0.6048 | 0.5229–0.6986 | 0.02 |

> **Engineering insight:** Kernel methods (`GBLUP`, `RKHS`) deliver sub-second throughput (**0.02–0.04 s/split**), tree ensembles (`RF`, `LightGBM`, `XGBoost`) capture non-additive interactions in **0.23–4.45 s/split**, and Bayesian MCMC models (`BayesA/B/C`, `BL`, `BRR`) run reliably inside isolated R workers in **11.77–25.44 s/split**. All 33 registered platform GS engines are audited in [`33_models_audit.json`](33_models_audit.json).

---

## Case 3 — Multi-Trait QTL Interval Mapping, Gene-Structure Reconstruction & GO/KEGG ORA

### 3.1 Data Provenance & Coordinate System
- **Reference:** Yang, J. *et al.* Rice multi-trait QTL / pan-genome study. *Nature Communications* **16**, 3171 (2025). DOI: `10.1038/s41467-025-58081-1`.
- **Input Datasets:**
  - **156 multi-trait rice QTL intervals** (0-based half-open coordinates) spanning **6 traits**: Grain length (`GL`, **51**), Thousand-grain weight (`TGW`, **51**), Grain width (`GW`, **32**), Plant height (`PH`, **17**), Days to heading (`DTH`, **4**), and Panicle number (`PN`, **1**), forming **35** multi-trait pleiotropic hotspots across Chr1–Chr12.
  - **MSU7 rice reference gene models**: **55,801** annotated gene records (GFF3 format) and paired **GO** (41,716 mapping rows across 1,712 tested terms) / **KEGG** (4,626 mapping rows across 118 tested terms) functional tables.

### 3.2 Step-by-Step Workflow in iBreed (`Module 02` & `Module 06`)
1. **Step 1 — Intake & Coordinate Normalization (`Module 02`):** Register the 156 QTL intervals, MSU7 GFF3 gene models, and GO/KEGG term mappings; strictly validate chromosome naming (`Chr1`–`Chr12`), 0-based half-open overlap intervals vs. 1-based closed GFF3 coordinates.
2. **Step 2 — Two-Tier Interval-to-Gene Overlap (`bioframe 0.7.2`):**
   - **Tier 1 (Current interactive UI parser quota):** Run the strict platform parser on the two lead windows (`qGW10-2` and `qGL11-1`; `1,375` annotation rows / `76,744` B) and verify **100%** overlap parity including exact `overlap_bp`.
   - **Tier 2 (Full genome-wide audit):** Execute the same `bioframe` engine on all **156 QTLs × 55,801 MSU7 genes** (`4.76 MB`) against an independent brute-force ground-truth reference.
3. **Step 3 — GFF3 SQLite Indexing & Exact Gene Structure (`gffutils 0.13`):** Index **7,670** GFF3 gene records covering lead windows (`1,099,317` B), query all **124** lead-window genes, and reconstruct exact transcript-level `5'UTR` / `CDS` / `intron` / `3'UTR` coordinates and render SVG/PNG tracks (`matplotlib 3.10.9`).
4. **Step 4 — Hypergeometric ORA & Cross-Language Audit (`SciPy` vs. R `phyper`):** Perform one-sided hypergeometric over-representation tests with Benjamini-Hochberg FDR (`q < 0.05`) on both GO and KEGG ontologies and cross-check top GO *P*-values against R's `phyper`.

### 3.3 Verified Step-by-Step Plots & Results

#### Step 2 — 156 Multi-Trait QTL Intervals & 12,898 Exact QTL–Gene Pairs

![Case 3 Step 2: QTL Distribution and Overlap Map](../docs/assets/benchmarks/case3_step1_qtl_distribution.png)

#### Steps 3–4 — GFF3 Gene-Structure Reconstruction & GO Over-Representation Analysis

![Case 3 Steps 3–4: Gene Structures and GO ORA](../docs/assets/benchmarks/case3_step2_gene_structure_ora.png)

#### A. Interval Overlap & GFF3 Gene-Structure Reconstruction

| Audit Stage | Input Scale | Result | Exact Match / Recovery | Runtime |
| :--- | :--- | :--- | :---: | :---: |
| **Tier 1: `bioframe 0.7.2`** (`qGW10-2`, `qGL11-1`) | 1,375 rows (`76.7 KB`) | **124** hits vs. 124 truth | **100%** (incl. `overlap_bp`) | **0.656 s** |
| — `qGW10-2` published candidates | — | `LOC_Os10g37280`, `LOC_Os10g37640` | **2 / 2** recovered | — |
| — `qGL11-1` published candidates | — | `LOC_Os11g05480`, `LOC_Os11g05552`, `LOC_Os11g05570`, `LOC_Os11g05640`, `LOC_Os11g05930` | **5 / 5** recovered | — |
| **Tier 2: `bioframe 0.7.2`** (full genome) | **156 QTLs × 55,801 genes** | **12,898** pairs (**10,060** unique genes) | **100%** (0 missing, 0 extra) | **0.938 s** |
| **Tier 1: `gffutils 0.13`** (SQLite GFF3) | 7,670 gene records (`1.10 MB`) | **124 / 124** matched, **0** unmatched | **100%** | **0.203 s** |
| **Track Rendering (`matplotlib 3.10.9`)** | `qGW10-2` (63 genes) / `qGL11-1` (61 genes) | SVG + PNG locus tracks | Verified visual tracks | **1.203 s / 1.141 s** |

#### B. Reconstructed Representative Gene Coordinates

| Gene | MSU7 Locus / Transcript | Chrom & Strand | Genomic Span (1-based) | CDS Exons | 5'UTR Span | 3'UTR Span |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| ***GW10.2*** | `LOC_Os10g37640` / `.1` | `Chr10` (`−`) | `20,140,647–20,144,863` | **5** CDS segments | `20,144,751–20,144,863` | `20,140,647–20,140,871` |
| ***GL11*** | `LOC_Os11g05930` / `.1` | `Chr11` (`+`) | `2,788,996–2,793,735` | **8** CDS segments | `2,789,002–2,789,006` | `2,793,483–2,793,735` |

#### C. Full-156-QTL GO Over-Representation Analysis (`7,539` query vs. `38,864` background; `1,712` terms; **0.110 s**)

| GO Term | Description | *K* | *k* | Fold | *P* (`SciPy`) | *P* (R `phyper`) | FDR *q* |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GO:0035556`** | intracellular signal transduction | 19 | 13 | 3.53× | `4.526e-06` | `4.52604e-06` | **0.007749** |
| **`GO:0009733`** | response to auxin | 60 | 26 | 2.23× | `1.936e-05` | `1.93588e-05` | **0.016410** |
| **`GO:0003677`** | DNA binding | 1,219 | 293 | 1.24× | `2.875e-05` | `2.87473e-05` | **0.016410** |

> **Scope & UI quota note:** Case 3 verifies *software correctness and cross-language numerical equivalence* (not *de novo* biological discovery). In the default public interactive UI, conservative upload quotas currently cap single-file interval annotation at `5,000 rows / 256 KB` and ORA enrichment at `128 query / 5,000 background / 20,000 mapping rows` to safeguard shared server memory; full genome-wide execution (`55,801` genes, `41,716` GO rows) runs identically via the underlying Dockerized engine in self-hosted deployments.

---

## Additional Polyploid Benchmark — Autotetraploid Potato (4×)

To validate native polyploid (`0–4` allele dosage) handling beyond diploid rice, iBreed was audited on the **Mosslunda** trial from Selga *et al.* (2022, DOI: `10.1007/s00122-022-04065-4`):
- **Cohort transparency:** **668 / 669** clones with **10,545** SNP dosage columns (`clone` ID + 10,545 SNPs = 10,546 CSV columns; clone `1350006` appears only at the `Ume` site and is absent from `Mosslunda`).
- **4× Relationship Matrix (`AGHmatrix 3.0.3`):** VanRaden `ratio=TRUE, ploidy.correction=TRUE` in **9.484 s** (symmetry max error **0.0**, diagonal mean **0.9052**, off-diagonal mean **−0.0014**).
- **5-fold CV (`seed=42`, training-only standardization):**
  - Tuber weight (`TW`, *n* = 668): fold-mean *r* = **0.7338–0.7515** (`GBLUP` 0.7338, `Ridge` 0.7362, `RF` 0.7457, `ExtraTrees` 0.7515).
  - Tuber number (`TN`, *n* = 646): fold-mean *r* = **0.7088–0.7275**.
  - Average tuber weight (`ATW`, *n* = 646): fold-mean *r* = **0.3803–0.4228**.
- Full structured JSON: [`tetraploid_potato_4x_audit.json`](tetraploid_potato_4x_audit.json).

![Additional 4x Benchmark: Autotetraploid Potato 5-Fold CV](../docs/assets/benchmarks/case4_tetraploid_potato_4x.png)

---

*For the Simplified Chinese version of this guide, see [BENCHMARK_CASES_zh.md](BENCHMARK_CASES_zh.md).*
