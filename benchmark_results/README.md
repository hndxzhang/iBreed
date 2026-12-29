# Benchmark Results & Supporting Verification Ledger

- **[`BENCHMARK_CASES.md`](BENCHMARK_CASES.md) / [`BENCHMARK_CASES_zh.md`](BENCHMARK_CASES_zh.md)**: Detailed step-by-step documentation (English & Simplified Chinese) of iBreed's **three published rice benchmark case studies**—covering dataset provenance/DOIs, sample & marker counts, exact QC/modeling parameters, and verified outcomes—plus the real **4× autotetraploid potato** validation:
  1. **Case 1 — PCA & Mixed-Model GWAS**: Zhao *et al.* (2011), *Nat. Commun.* 2: 467 (`10.1038/ncomms1467`) — RDP1 `413 × 36,901` SNPs (PCA) and `383 × 29,166` valid SNPs (Plant height GWAS, *SD1* locus).
  2. **Case 2 — Multi-Model Genomic Selection (GS)**: Quesada-Traver *et al.* (2025), *BMC Genomics* 26: 953 (`10.1186/s12864-025-12129-0`; Zenodo `10.5281/zenodo.15348871`) — EasyGeSe rice v3 across 10 R/Python engines (`Flowering_time_at_Faridpur` `n=281`, `Plant_height` `n=352`, `27,232` SNPs).
  3. **Case 3 — QTL Interval Mapping, Gene Structure & GO/KEGG ORA**: Yang *et al.* (2025), *Nat. Commun.* 16: 3171 (`10.1038/s41467-025-58081-1`) — `156` QTL intervals × `55,801` MSU7 genes (`bioframe 0.7.2`, `gffutils 0.13`, `SciPy` ORA).
- **`three_rice_benchmarks_summary.json`**: Machine-readable summary metrics for all three published rice benchmarks (PCA, GWAS, 10-model GS per-split statistics & runtime scaling, QTL overlap, gene-structure coordinates, and GO ORA cross-checks).
- **`github_demo_summary.json`**: Structured JSON output reproduced directly from `test_data/` via `python scripts/run_github_demo.py` (Maize VanRaden GRM & PCA, Barley 859-edge pedigree founder analysis, 4× Potato `MASPOT_first12.vcf` 768-clone 0–4 allele dosage spectrum, and Field/Weather trial summary; paired figure saved at `../docs/assets/ibreed_github_demo_results.png`).
- **`Supporting_Tables_S1-S5_iBreed.xlsx`**: Complete 5-worksheet supporting workbook covering:
  - `Table_S1_Modules`: 10 core modules, pinned software versions, statistical methods, and guardrails
  - `Table_S2_33_GS_Models`: Full 33-engine R/Python GS registry and per-model lifecycle + smoke audit
  - `Table_S3_Validation_38Files`: Complete 38-file multi-crop intake validation inventory
  - `Table_S4_4xPotato_and_Audit`: Real autotetraploid potato 4× CV results + 3-tier verification decomposition + BYOK security audit
  - `Table_S5_Platform_Comparison`: Multi-dimensional comparison across web crop breeding platforms (`iBreed`, `Smart Breeding Platform / SBP`, `Breedbase`, `BMS`)
- **`tetraploid_potato_4x_audit.json`**: Raw JSON metrics from the 668-clone × 10,545-SNP autotetraploid potato validation (`AGHmatrix` 4× **G** + 5-fold CV for `TW`, `TN`, `ATW`; Selga *et al.* 2022, `10.1007/s00122-022-04065-4`).
- **`33_models_audit.json`**: Per-model runtime verification log for all 33 GS Worker engines.
