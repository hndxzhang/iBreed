# iBreed (v1.0)

[![Live Server](https://img.shields.io/badge/Live%20Web-bioinformatics.hainanu.edu.cn-0F766E)](https://bioinformatics.hainanu.edu.cn/)
[![Docker](https://img.shields.io/badge/Deployment-Docker%20Compose-2563EB)](#docker-deployment-self-hosting)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**iBreed** is an open, zero-code, AI agent–assisted web platform for reproducible, end-to-end crop breeding. It unifies 10 core modules—spanning germplasm management, multi-environment phenotyping, GWAS, gene mining, 33-engine R/Python genomic selection (GS), crossing design, field trials, and multi-trait parent decision—within a single Linux Docker–deployed workspace.

- **Online Web Platform (Zero Installation):** <https://bioinformatics.hainanu.edu.cn/>
- **GitHub Repository:** <https://github.com/hndxzhang/iBreed>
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

1. Open **<https://bioinformatics.hainanu.edu.cn/>** in a modern browser (Chrome / Edge / Firefox).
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

## Reproducible Multi-Crop Verification & Supporting Results (`benchmark_results/`)

You can locally reproduce the GitHub multi-crop verification suite directly from the bundled [`test_data/`](test_data/README.md) files without installing R or Docker:

```bash
pip install numpy pandas scipy scikit-learn matplotlib
python scripts/run_github_demo.py
```

Running `scripts/run_github_demo.py` regenerates the verification figure and structured summary metrics (`benchmark_results/github_demo_summary.json`) across **Maize** (`12` lines × `12` Chr1 SNPs; `PC1 = 29.82%`, `PC2 = 19.80%`, VanRaden GRM diagonal mean `1.915`), **Barley** (`859` pedigree edges across `546` unique nodes + `24` BARN accessions from `9` countries spanning `1942–2011`), **Autotetraploid Potato (4×)** (`12` SNPs × `768` clones = `9,216` genotype calls, `88.57%` mean call rate, `0.1211` mean 4× MAF), and **Field & Weather** (`200` plots across a `10×20` spatial grid paired with `14` daily NASA POWER weather records):

![iBreed Multi-Crop Demo Verification Suite](docs/assets/ibreed_github_demo_results.png)

All supporting tables and verifiable benchmark logs are archived in [`benchmark_results/`](benchmark_results/README.md):
- [`github_demo_summary.json`](benchmark_results/github_demo_summary.json): Structured output regenerated by `scripts/run_github_demo.py` directly from `test_data/`.
- [`Table_S1-S5_iBreed_iMeta.xlsx`](benchmark_results/Table_S1-S5_iBreed_iMeta.xlsx): Full 5-sheet workbook (10 modules, 33 GS model verification ledger, 38-file intake suite, 4× potato CV results + 3-tier audit, and 7-platform comparison).
- [`tetraploid_potato_4x_audit.json`](benchmark_results/tetraploid_potato_4x_audit.json): Real 668-clone × 10,545-SNP autotetraploid potato (`AGHmatrix` 4× **G** + 5-fold CV for `TW`, `TN`, `ATW`).
- [`33_models_audit.json`](benchmark_results/33_models_audit.json): Reproducible per-model verification log across 33 R/Python GS engines.

---

## License & Citation

This project is released under the [MIT License](LICENSE). If you use iBreed in your research, please cite the accompanying *iMeta* Short Communication (manuscript under review).
