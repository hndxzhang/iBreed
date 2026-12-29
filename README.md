# iBreed (v1.0)

[![Live Server](https://img.shields.io/badge/Live%20Web-ibreed.duckdns.org-0F766E)](http://ibreed.duckdns.org)
[![Docker](https://img.shields.io/badge/Deployment-Docker%20Compose-2563EB)](#docker-deployment-self-hosting)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**iBreed** is an open, zero-code, AI agent–assisted web platform for reproducible, end-to-end crop breeding. It unifies 10 core modules—spanning germplasm management, multi-environment phenotyping, GWAS, gene mining, 33-engine R/Python genomic selection (GS), crossing design, field trials, and multi-trait parent decision—within a single Linux Docker–deployed workspace.

- **Online Web Platform (Zero Installation):** <http://ibreed.duckdns.org>
- **GitHub Repository:** <https://github.com/hndxzhang/iBreed>
- **Three Published Rice Benchmarks (Detailed Steps & Data):** [benchmark_results/BENCHMARK_CASES.md](benchmark_results/BENCHMARK_CASES.md) | [中文详解](benchmark_results/BENCHMARK_CASES_zh.md)
- **中文说明文档:** [README_zh.md](README_zh.md)
- **中文网页图文教程:** [docs/tutorial_zh.md](docs/tutorial_zh.md)
- **中文网页操作演示视频:** [demo_video/iBreed_Web_Demo_ZH.mp4](demo_video/iBreed_Web_Demo_ZH.mp4)

---

## Overview

![iBreed Platform Architecture Overview](docs/assets/ibreed_github_overview.png)

### 10 Core Modules & One-to-One Representative Tools

| No. | Module | Core Capabilities | Key R / Python / CLI Engines |
| :--- | :--- | :--- | :--- |
| **01** | **Breeding Agent (BYOK)** | Natural-language breeding Q&A, 13 domain prompt specs, local 7-class data recognition, read-only SQLite preflight, human-approved DAG orchestration | Python 3.11, FastAPI, SQLite (`mode=ro`), OpenAI-compatible BYOK gateway |
| **02** | **Data Center & BrAPI** | CSV/TSV/XLSX/HapMap/VCF intake, explicit ploidy/dosage declaration, `bcftools` VCF-to-dosage conversion, SHA-256 lineage, BrAPI v2.1 read APIs | `bcftools` 1.25 / `htslib` 1.25, `pandera`, `jsonschema` |
| **03** | **Germplasm** | Accession library, Kosaraju cycle-checked pedigree explorer, additive **A**, polyploid VanRaden **G**, Martini **H** matrices, MGIDI evaluation | `AGHmatrix` 3.0.3, `adegenet` 2.1.11, `metan` 1.19.0, `@dagrejs/dagre` |
| **04** | **Phenotyping** | Outlier flagging (1.5×IQR), REML BLUE/BLUP, broad-sense heritability (*H*²), RCBD diagnostics, multi-environment G×E AMMI | `sommer` 4.5.12, `lme4` 2.1-0, `statgenSTA` 1.0.15, `statgenGxE` 1.0.11 |
| **05** | **Genomics** | Marker QC, structure PCA, kinship matrix, LD decay (*r*/*r*²), SVD linear GWAS (Manhattan & QQ plots) | `scikit-allel` 1.3.9, `scikit-learn` 1.9.0, NumPy, SciPy |
| **06** | **Gene Discovery** | Interval-to-gene overlap mapping, GFF3 gene lookup, hypergeometric over-representation analysis (ORA), gene-structure tracks | `bioframe` 0.7.2, `gffutils` 0.13, SciPy |
| **07** | **Genomic Selection (GS)** | Pre-modeling QC, column-mean imputation, standardized PCA, mixed-model GWAS, 33 source-pinned GS models, frozen external prediction | `rrBLUP`, `BGLR`, `glmnet`, `e1071`, `PyTorch` 2.12, `XGBoost`, `LightGBM`, `CatBoost` |
| **08** | **Breeding Design** | MILP crossing optimization, hypergeometric progeny-dosage convolution, additive & multi-generation genetic-gain simulation | `scipy.optimize.milp` (HiGHS), NumPy PCG64 |
| **09** | **Field Trials** | Deterministic PCG64 RCBD layouts, interactive field grid, plot registry, daily environmental summaries | NumPy 2.4.6 (`SeedSequence`) |
| **10** | **Breeding Decision** | Hard-constrained weighted percentile ranking, diversity-constrained parent selection (`G_ij <= tau`), trait-weight sensitivity | SciPy HiGHS MILP, `rankdata`, `spearmanr` |

---

## Quick Start (Zero-Code Web Usage)

No R, Python, or command-line environment is required to use iBreed online:

1. Open **<http://ibreed.duckdns.org>** in a modern browser (Chrome / Edge / Firefox).
2. Switch language (`English` / `简体中文`) and theme (`Light` / `Dark`) in the top-right bar.
3. Click **`Preview Mode`** (`预览模式`) to explore all 10 modules immediately, or sign in and click **`Isolated DEMO Sandbox`** (`隔离示例沙盒`) to run genuine backend Worker computations on preloaded datasets without touching production tables.
4. For step-by-step illustrated instructions and a full walkthrough video, see **[docs/tutorial_zh.md](docs/tutorial_zh.md)** and **[demo_video/iBreed_Web_Demo_ZH.mp4](demo_video/iBreed_Web_Demo_ZH.mp4)**.

---

## Docker Deployment (Self-Hosting)

iBreed uses version-locked multi-environment Docker images (`Dockerfile.runtime` + `Dockerfile.backend` + `Dockerfile.frontend`) so that R 4.6.2 (5 R library trees), Python 3.11 (5 CPython virtual environments), and `bcftools` 1.25 run identically across Windows and Linux servers without host dependency conflicts.

### 1. Clone and configure

```bash
git clone https://github.com/hndxzhang/iBreed.git
cd iBreed/deploy/docker
cp .env.example .env
# Edit .env to set IGS_PUBLIC_HOSTS and IGS_PUBLIC_ORIGINS for your server domain/IP
```

### 2. Build and start from source / exported images

```bash
# Option A: Build and start with full backend + frontend context
docker compose -f docker-compose.yml build
docker compose -f docker-compose.yml up -d

# Option B: Deploy from pre-built image archive (ibreed-v1.0-images.tar)
docker load -i ibreed-v1.0-images.tar
docker compose -f docker-compose.images.yml up -d
```

### 3. Smoke check

```bash
bash smoke-test.sh
# Expected health endpoint response: {"status":"ok", "worker_alive":true, "database":"ok"}
```

Full Chinese Linux deployment notes are available in [`deploy/docker/README_CN.md`](deploy/docker/README_CN.md).

---

## Curated Test Data (`test_data/`)

Representative multi-crop test files covering seven breeding data classes are provided in [`test_data/`](test_data/README.md):

- **Barley (`BARN`)**: `barn_materials.csv`, `barley_pedigree_edges.csv`
- **Maize (`GAPIT`)**: `maize_phenotype_wide.csv`, `maize_numeric_matrix.csv`, `maize_marker_map.csv`
- **Field Layout & Weather**: `field_sample.csv` (PhenoApps Field Book), `external_weather_daily.csv` (NASA POWER)
- **Autotetraploid Potato (4×, `MASPOT`)**: `MASPOT_first12.vcf`, `potato_tetraploid_alt_dosage.csv`

---

## Three Published Rice Benchmark Case Studies

All three published rice benchmarks (plus a real **4× autotetraploid potato** validation) are showcased directly below—complete with source citations/DOIs, step-by-step iBreed workflows, and standalone verification plots. Full per-model tables and machine-readable outputs are also archived in **[`benchmark_results/BENCHMARK_CASES.md`](benchmark_results/BENCHMARK_CASES.md)** ([中文详解](benchmark_results/BENCHMARK_CASES_zh.md)) and **[`benchmark_results/three_rice_benchmarks_summary.json`](benchmark_results/three_rice_benchmarks_summary.json)**.

| Case | Task | Source Study & DOI | Cohort & Scale | Key Verified Result |
| :--- | :--- | :--- | :--- | :--- |
| **Case 1** | Population Structure PCA & Mixed-Model GWAS | Zhao *et al.* (2011), *Nat. Commun.* 2: 467 (`10.1038/ncomms1467`) | 413 lines × 36,901 SNPs (PCA); 383 lines × 29,166 valid SNPs (GWAS) | `PC1 = 34.0%`, `PC2 = 9.9%` (`\|r\| ≥ 0.99999` vs. paper); lead SNP `id1024159` (Chr1: 38.11 Mb, near *SD1*), −log₁₀(*P*) = **6.20**, *λ*<sub>GC</sub> = **0.935**, *r* vs. official *P* = **0.8451** |
| **Case 2** | 10-Model R/Python Genomic Selection (GS) | Quesada-Traver *et al.* (2025), *BMC Genomics* 26: 953 (`10.1186/s12864-025-12129-0`, Zenodo `10.5281/zenodo.15348871`) | 281 (`Flowering_time`) / 352 (`Plant_height`) lines × 27,232 SNPs | Flowering time (25 splits/model): mean *r* **0.3693–0.4274**; Plant height (5–25 splits/model): mean *r* **0.6064–0.6637** |
| **Case 3** | QTL Interval Mapping, Gene Structure & GO/KEGG ORA | Yang *et al.* (2025), *Nat. Commun.* 16: 3171 (`10.1038/s41467-025-58081-1`) | 156 multi-trait QTL intervals + 55,801 MSU7 genes | **12,898 / 12,898** QTL–gene pairs exact match (**10,060** unique genes, **0.938 s**); **7/7** candidates in `qGW10-2` & `qGL11-1`; `gffutils` **124/124** (**0.203 s**); **3** FDR *q* < 0.05 GO terms (**0.110 s**) |
| **Add-on (4×)** | Autotetraploid Potato Genomic Selection | Selga *et al.* (2022), *Theor. Appl. Genet.* (`10.1007/s00122-022-04065-4`) | Mosslunda: **668 / 669** clones × **10,545** SNPs (`0–4` dosage) | `TW` **0.7338–0.7515**; `TN` **0.7088–0.7275**; `ATW` **0.3803–0.4228**; `AGHmatrix` 4× **G** max symmetry error **0.0** |

### Case 1 — Population Structure PCA & Mixed-Model GWAS (Zhao *et al.*, 2011)

- **Data & Source:** Rice Diversity Panel 1 (`10.1038/ncomms1467`) — `sativas413.ped` (**413** accessions × **36,901** SNPs across 6 subpopulations: `TRJ` 97, `TEJ` 96, `IND` 87, `ADMIX` 62, `AUS` 57, `AROMATIC` 14) + `Rice_GWAS_Delivery/` Plant height cohort (**383** matched accessions × **36,901** SNPs) + official `MixedModel_Pval_all.txt` / `Naive_Pval_all.txt`.
- **Workflow in iBreed:** **Step 1 (`Data Center`)** register diploid (`2×`) `0/1/2` genotype, phenotype & map with SHA-256 checksum → **Step 2 (`Marker QC`)** per-marker mean imputation & `MAF >= 0.01` (retaining **29,166** valid SNPs) → **Step 3 (`PCA`)** standardized SVD PCA (**2.96 s**): `PC1 = 34.0%`, `PC2 = 9.9%` (published: `34.3% / 9.8%`, `|r| = 1.00000 / 0.99999`) → **Step 4 (`Q+K LMM vs. Naive OLS`)** VanRaden kinship **K** + top 4 PCs (**Q**), REML variance estimation (**0.30 s**, `h² = 0.781`, `λ_GC = 0.935`), recovering lead SNP **`id1024159`** (Chr1: `38.11 Mb`, near *SD1* `~38.38 Mb`, `−log₁₀P = 6.20`, above Bonferroni `5.868`; `r = 0.8451` vs. official mixed-model *P*-values), whereas unadjusted Naive OLS inflates to `30.28`.

![Case 1 Step 3: Population Structure PCA](docs/assets/benchmarks/case1_step1_pca_structure.png)

![Case 1 Step 4: Q+K LMM GWAS Manhattan and QQ Plot](docs/assets/benchmarks/case1_step2_gwas_manhattan_qq.png)

### Case 2 — Multi-Model Cross-Language Genomic Selection (EasyGeSe Rice v3, Quesada-Traver *et al.*, 2025)

- **Data & Source:** EasyGeSe rice v3 (`10.1186/s12864-025-12129-0`; Zenodo `10.5281/zenodo.15348871`) — `Flowering_time_at_Faridpur` (**281** lines × **27,232** SNPs) and `Plant_height` (**352** lines × **27,232** SNPs).
- **Workflow in iBreed:** **Step 1 (`Data Center`)** SHA-256 intake & ID intersection → **Step 2 (`Leak-Free QC`)** centering, scaling & imputation fitted strictly inside each training fold → **Step 3 (`CV Splits`)** shared 5-repeat × 5-fold cross-validation partitions (**25/25 splits** for all 10 models on Flowering time; exact evaluated counts `5 / 15 / 25` reported per engine on Plant height) → **Step 4 (`10 R/Python Engines`)** Parametric (`GBLUP`, `BRR`, `BL`, `BayesA/B/C`), Semi-parametric (`RKHS`), and Non-parametric (`RF`, `LightGBM`, `XGBoost`).
- **Key Findings:** Flowering time mean *r* = **0.3693–0.4274** (`XGBoost` highest); Plant height mean *r* = **0.6064–0.6637** (`XGBoost` highest). Kernel engines run in **0.02–0.04 s/split**, tree ensembles in **0.23–4.45 s/split**, and Bayesian MCMC in **11.77–25.44 s/split**. Full 10-model numerical tables are in [`BENCHMARK_CASES.md`](benchmark_results/BENCHMARK_CASES.md#24-verified-out-of-fold-results--flowering_time_at_faridpur-n--281-m--27232).

![Case 2 Step 4: Multi-Model GS Accuracy](docs/assets/benchmarks/case2_step1_gs_accuracy.png)

![Case 2 Step 4: Runtime Scaling and Per-Split Compute Profile](docs/assets/benchmarks/case2_step2_runtime_scaling.png)

### Case 3 — Multi-Trait QTL Mapping, Gene Structure & GO/KEGG ORA (Yang *et al.*, 2025)

- **Data & Source:** `10.1038/s41467-025-58081-1` — **156** rice QTL intervals (0-based half-open) across 6 traits (`GL` 51, `TGW` 51, `GW` 32, `PH` 17, `DTH` 4, `PN` 1; **35** pleiotropic hotspots) + **55,801** MSU7 GFF3 gene models + GO (`41,716` rows, `1,712` terms) and KEGG (`4,626` rows, `118` terms) mappings.
- **Workflow in iBreed:** **Step 1 (`Data Center`)** coordinate normalization (`Chr1–Chr12`) → **Step 2 (`bioframe 0.7.2`)** two-tier interval overlap: Tier 1 lead windows (`124/124` exact hits in **0.656 s**, recovering **7/7** published candidates in `qGW10-2` & `qGL11-1`) and Tier 2 full genome (`156 × 55,801` → **12,898 / 12,898** exact pairs, **10,060** unique genes, 0 missing/extra, **0.938 s**) → **Step 3 (`gffutils 0.13`)** SQLite GFF3 indexing (`124/124` matched in **0.203 s**), reconstructing *GW10.2* (`LOC_Os10g37640`, Chr10 `−`, **5** CDS) and *GL11* (`LOC_Os11g05930`, Chr11 `+`, **8** CDS) → **Step 4 (`SciPy` vs. R `phyper`)** hypergeometric ORA (**0.110 s**), identifying **3** FDR *q* < 0.05 GO terms (`GO:0035556` *q* = `0.00775`, `GO:0009733` *q* = `0.0164`, `GO:0003677` *q* = `0.0164`).

![Case 3 Step 2: QTL Distribution and Overlap Map](docs/assets/benchmarks/case3_step1_qtl_distribution.png)

![Case 3 Steps 3–4: Gene Structures and GO ORA](docs/assets/benchmarks/case3_step2_gene_structure_ora.png)

### Additional Polyploid Benchmark — Autotetraploid Potato (4×, Selga *et al.*, 2022)

- **Data & Source:** Mosslunda trial (`10.1007/s00122-022-04065-4`) — **668 / 669** clones × **10,545** SNPs (`0–4` allele dosage; clone `1350006` is exclusive to `Ume`).
- **Workflow & Result:** `AGHmatrix 3.0.3` 4× VanRaden **G** (`ratio=TRUE, ploidy.correction=TRUE`, **9.484 s**, max symmetry error **0.0**, diagonal mean `0.9052`) + 5-fold CV (`seed=42`, training-only standardization): `TW` (*n*=668) **0.7338–0.7515**, `TN` (*n*=646) **0.7088–0.7275**, `ATW` (*n*=646) **0.3803–0.4228** (full JSON: [`tetraploid_potato_4x_audit.json`](benchmark_results/tetraploid_potato_4x_audit.json)).

![Additional 4x Benchmark: Autotetraploid Potato 5-Fold CV](docs/assets/benchmarks/case4_tetraploid_potato_4x.png)

---

## Reproducible Multi-Crop Verification & Supporting Results (`benchmark_results/`)

You can locally reproduce the GitHub multi-crop verification suite directly from the bundled [`test_data/`](test_data/README.md) files without installing R or Docker:

```bash
pip install numpy pandas scipy scikit-learn matplotlib
python scripts/run_github_demo.py
```

Running `scripts/run_github_demo.py` regenerates the verification figure and structured summary metrics (`benchmark_results/github_demo_summary.json`) across **Maize** (`12` lines × `12` Chr1 SNPs; `PC1 = 29.82%`, `PC2 = 19.80%`, VanRaden GRM diagonal mean `1.915`), **Barley** (`859` pedigree edges across `546` unique nodes + `24` BARN accessions from `9` countries spanning `1942–2011`), **Autotetraploid Potato (4×)** (`12` SNPs × `768` clones = `9,216` genotype calls, `88.57%` mean call rate, `0.1211` mean 4× MAF), and **Field & Weather** (`200` plots across a `10×20` spatial grid paired with `14` daily NASA POWER weather records):

![iBreed Multi-Crop Demo Verification Suite](docs/assets/ibreed_github_demo_results.png)

All supporting tables and verifiable benchmark logs are archived in [`benchmark_results/`](benchmark_results/README.md):
- [`BENCHMARK_CASES.md`](benchmark_results/BENCHMARK_CASES.md) / [`BENCHMARK_CASES_zh.md`](benchmark_results/BENCHMARK_CASES_zh.md): Complete step-by-step provenance, parameters, and outcomes for the three published rice benchmarks + 4× potato validation.
- [`three_rice_benchmarks_summary.json`](benchmark_results/three_rice_benchmarks_summary.json): Machine-readable summary metrics for all three published rice benchmarks.
- [`github_demo_summary.json`](benchmark_results/github_demo_summary.json): Structured output regenerated by `scripts/run_github_demo.py` directly from `test_data/`.
- [`Supporting_Tables_S1-S5_iBreed.xlsx`](benchmark_results/Supporting_Tables_S1-S5_iBreed.xlsx): Full 5-sheet workbook (10 modules, 33 GS model verification ledger, 38-file intake suite, 4× potato CV results + 3-tier audit, and web breeding platform comparison).
- [`tetraploid_potato_4x_audit.json`](benchmark_results/tetraploid_potato_4x_audit.json): Real 668-clone × 10,545-SNP autotetraploid potato (`AGHmatrix` 4× **G** + 5-fold CV for `TW`, `TN`, `ATW`).
- [`33_models_audit.json`](benchmark_results/33_models_audit.json): Reproducible per-model verification log across 33 R/Python GS engines.

---

## License & Citation

This project is released under the [MIT License](LICENSE). If you use iBreed in your research, please cite this repository (<https://github.com/hndxzhang/iBreed>) and acknowledge the iBreed platform (<http://ibreed.duckdns.org>).
