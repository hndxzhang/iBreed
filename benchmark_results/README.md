# Benchmark Results & Supporting Verification Ledger

- **`github_demo_summary.json`**: Structured JSON output reproduced directly from `test_data/` via `python scripts/run_github_demo.py` (Maize VanRaden GRM & PCA, Barley 859-edge pedigree founder analysis, 4× Potato `MASPOT_first12.vcf` 768-clone 0–4 allele dosage spectrum, and Field/Weather trial summary; paired figure saved at `../docs/assets/ibreed_github_demo_results.png`).
- **`Table_S1-S5_iBreed_iMeta.xlsx`**: Complete 5-worksheet *iMeta* Supporting Information tables covering:
  - `Table_S1_Modules`: 10 core modules, pinned software versions, statistical methods, and guardrails
  - `Table_S2_33_GS_Models`: Full 33-engine R/Python GS registry and per-model lifecycle + smoke audit
  - `Table_S3_Validation_38Files`: Complete 38-file multi-crop intake validation inventory
  - `Table_S4_4xPotato_and_Audit`: Real autotetraploid potato 4× CV results + 3-tier verification decomposition + BYOK security audit
  - `Table_S5_Platform_Comparison`: Multi-dimensional comparison across 7 breeding platforms/toolkits
- **`tetraploid_potato_4x_audit.json`**: Raw JSON metrics from the 668-clone × 10,545-SNP autotetraploid potato validation (`AGHmatrix` 4× **G** + 5-fold CV for `TW`, `TN`, `ATW`).
- **`33_models_audit.json`**: Per-model runtime verification log for all 33 GS Worker engines.
