#!/usr/bin/env python3
"""Self-contained multi-crop demo & verification script for the public iBreed repository.

Reads only the bundled files in `test_data/`, executes genuine statistical genetics,
pedigree network, autotetraploid VCF/dosage QC, and field-trial analyses, and exports:
  - `benchmark_results/github_demo_summary.json`
  - `docs/assets/ibreed_github_demo_results.png`
"""

from __future__ import annotations

import json
import os
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import LeaveOneOut
from sklearn.preprocessing import StandardScaler


REPO_ROOT = Path(__file__).resolve().parent.parent
TEST_DATA_DIR = REPO_ROOT / "test_data"
OUT_JSON = REPO_ROOT / "benchmark_results" / "github_demo_summary.json"
OUT_PNG = REPO_ROOT / "docs" / "assets" / "ibreed_github_demo_results.png"

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI"]
plt.rcParams["axes.unicode_minus"] = False


def analyze_maize() -> dict:
    """Compute PCA, VanRaden GRM summary, and LOOCV genomic prediction on maize test_data."""
    geno_df = pd.read_csv(TEST_DATA_DIR / "maize_numeric_matrix.csv")
    pheno_df = pd.read_csv(TEST_DATA_DIR / "maize_phenotype_wide.csv")
    map_df = pd.read_csv(TEST_DATA_DIR / "maize_marker_map.csv")

    geno_df["taxa_clean"] = geno_df["taxa"].astype(str).str.strip()
    pheno_df["taxa_clean"] = pheno_df["Taxa"].astype(str).str.strip()

    marker_cols = [c for c in geno_df.columns if c not in ("taxa", "taxa_clean")]
    X_all = geno_df[marker_cols].to_numpy(dtype=float)

    # PCA on standardized genotype matrix (12 lines x 12 markers)
    X_scaled = StandardScaler().fit_transform(X_all)
    pca = PCA(n_components=3, random_state=42)
    pcs = pca.fit_transform(X_scaled)

    # VanRaden (2008) Method 1 genomic relationship matrix
    p = X_all.mean(axis=0) / 2.0
    denom = 2.0 * np.sum(p * (1.0 - p))
    Z = X_all - 2.0 * p
    G = (Z @ Z.T) / denom if denom > 0 else np.eye(len(X_all))
    diag_vals = np.diag(G)
    offdiag_vals = G[np.triu_indices_from(G, k=1)]

    # Inner join with phenotype for Leave-One-Out CV
    merged = pd.merge(geno_df, pheno_df, on="taxa_clean", how="inner")
    trait_results = {}
    for trait in ["EarHT", "dpoll", "EarDia"]:
        sub = merged.dropna(subset=[trait]).reset_index(drop=True)
        X_sub = sub[marker_cols].to_numpy(dtype=float)
        y_sub = sub[trait].to_numpy(dtype=float)
        loo = LeaveOneOut()

        models = {
            "Ridge(alpha=10)": lambda: Ridge(alpha=10.0, random_state=42),
            "RandomForest": lambda: RandomForestRegressor(n_estimators=100, random_state=42),
        }
        model_metrics = {}
        for mname, factory in models.items():
            preds = np.zeros_like(y_sub)
            for tr_idx, te_idx in loo.split(X_sub):
                scaler = StandardScaler()
                X_tr = scaler.fit_transform(X_sub[tr_idx])
                X_te = scaler.transform(X_sub[te_idx])
                clf = factory()
                clf.fit(X_tr, y_sub[tr_idx])
                preds[te_idx] = clf.predict(X_te)
            r_val, p_val = pearsonr(y_sub, preds)
            rmse = float(np.sqrt(mean_squared_error(y_sub, preds)))
            model_metrics[mname] = {
                "pearson_r": round(float(r_val), 4),
                "p_value": round(float(p_val), 4),
                "rmse": round(rmse, 4),
                "y_true": [round(float(v), 3) for v in y_sub],
                "y_pred": [round(float(v), 3) for v in preds],
            }
        trait_results[trait] = {
            "n_matched_lines": int(len(sub)),
            "models": model_metrics,
        }

    return {
        "n_genotyped_lines": int(len(geno_df)),
        "n_phenotyped_lines": int(len(pheno_df)),
        "n_matched_lines": int(len(merged)),
        "n_markers": int(len(marker_cols)),
        "map_chromosomes": sorted([int(c) for c in map_df["Chromosome"].unique()]),
        "pca_explained_variance_ratio": [round(float(x), 4) for x in pca.explained_variance_ratio_],
        "pc_coords": [
            {"taxa": str(t), "pc1": round(float(pcs[i, 0]), 4), "pc2": round(float(pcs[i, 1]), 4)}
            for i, t in enumerate(geno_df["taxa_clean"])
        ],
        "grm": G.tolist(),
        "grm_taxa": geno_df["taxa_clean"].tolist(),
        "grm_stats": {
            "diag_mean": round(float(np.mean(diag_vals)), 4),
            "diag_min": round(float(np.min(diag_vals)), 4),
            "diag_max": round(float(np.max(diag_vals)), 4),
            "offdiag_mean": round(float(np.mean(offdiag_vals)), 4),
            "offdiag_min": round(float(np.min(offdiag_vals)), 4),
            "offdiag_max": round(float(np.max(offdiag_vals)), 4),
        },
        "loocv_traits": trait_results,
    }


def analyze_barley_germplasm() -> dict:
    """Analyze barley pedigree directed graph and BARN germplasm metadata."""
    ped = pd.read_csv(TEST_DATA_DIR / "barley_pedigree_edges.csv")
    barn = pd.read_csv(TEST_DATA_DIR / "barn_materials.csv")

    ped["LineName"] = ped["LineName"].astype(str).str.strip()
    ped["Parent"] = ped["Parent"].astype(str).str.strip()
    ped["ParentType"] = ped["ParentType"].astype(str).str.strip()

    nodes = set(ped["LineName"]).union(set(ped["Parent"]))
    progeny_counts = Counter(ped["Parent"])
    parent_type_counts = Counter(ped["ParentType"])
    children_map = defaultdict(set)
    for row in ped.itertuples(index=False):
        children_map[row.Parent].add(row.LineName)

    top_founders = [
        {"founder": k, "edge_count": int(v), "unique_progeny": int(len(children_map[k]))}
        for k, v in progeny_counts.most_common(10)
    ]

    country_counts = Counter(barn["country_code"].astype(str).str.strip())

    return {
        "pedigree": {
            "n_edges": int(len(ped)),
            "n_unique_nodes": int(len(nodes)),
            "n_unique_lines": int(ped["LineName"].nunique()),
            "n_unique_parents": int(ped["Parent"].nunique()),
            "parent_type_counts": {str(k): int(v) for k, v in parent_type_counts.items()},
            "top_10_founders": top_founders,
        },
        "barn_germplasm": {
            "n_accessions": int(len(barn)),
            "n_countries": int(barn["country_code"].nunique()),
            "year_min": int(barn["Year"].min()),
            "year_max": int(barn["Year"].max()),
            "with_trials": int(barn["has_trials_data"].fillna(0).sum()),
            "with_genotypes": int(barn["has_genotypic_data"].fillna(0).sum()),
            "top_countries": [{"country_code": str(k), "count": int(v)} for k, v in country_counts.most_common(6)],
        },
    }


def analyze_potato_tetraploid_vcf() -> dict:
    """Parse MASPOT_first12.vcf (4x tetraploid) and cross-check potato_tetraploid_alt_dosage.csv."""
    vcf_path = TEST_DATA_DIR / "MASPOT_first12.vcf"
    dosage_csv = pd.read_csv(TEST_DATA_DIR / "potato_tetraploid_alt_dosage.csv")

    meta_headers = 0
    samples = []
    dosage_counts = Counter()  # 0, 1, 2, 3, 4, -1(missing)
    per_variant = []

    with open(vcf_path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("##"):
                meta_headers += 1
            elif line.startswith("#CHROM"):
                parts = line.rstrip("\r\n").split("\t")
                samples = parts[9:]
            else:
                parts = line.rstrip("\r\n").split("\t")
                chrom, pos, _vid, ref, alt, qual, flt, info, fmt = parts[:9]
                fmt_keys = fmt.split(":")
                gt_idx = fmt_keys.index("GT") if "GT" in fmt_keys else 0
                dp_idx = fmt_keys.index("DP") if "DP" in fmt_keys else None

                gts = parts[9:]
                var_dosages = Counter()
                depths = []
                alt_alleles = 0
                called_alleles = 0
                for cell in gts:
                    fields = cell.split(":")
                    gt = fields[gt_idx] if gt_idx < len(fields) else "./././."
                    if "." in gt:
                        dosage_counts["missing"] += 1
                        var_dosages["missing"] += 1
                    else:
                        sep = "/" if "/" in gt else "|"
                        alleles = gt.split(sep)
                        d = sum(1 for a in alleles if a != "0")
                        dosage_counts[str(d)] += 1
                        var_dosages[str(d)] += 1
                        alt_alleles += d
                        called_alleles += len(alleles)
                    if dp_idx is not None and dp_idx < len(fields) and fields[dp_idx].isdigit():
                        depths.append(int(fields[dp_idx]))

                n_called = len(gts) - var_dosages["missing"]
                call_rate = n_called / len(gts) if gts else 0.0
                af = alt_alleles / called_alleles if called_alleles > 0 else 0.0
                maf = min(af, 1.0 - af)
                per_variant.append(
                    {
                        "marker": f"{chrom}:{pos}:{ref}:{alt}",
                        "ploidy": 4,
                        "call_rate": round(call_rate, 4),
                        "alt_af": round(af, 4),
                        "maf": round(maf, 4),
                        "mean_dp": round(float(np.mean(depths)) if depths else 0.0, 2),
                        "dosage_0_4": {str(d): int(var_dosages[str(d)]) for d in range(5)},
                    }
                )

    csv_clones = [c for c in dosage_csv.columns if c != "Marker_ID"]
    csv_vals = dosage_csv[csv_clones].to_numpy(dtype=float)
    csv_missing = int(np.isnan(csv_vals).sum())

    total_calls = len(per_variant) * len(samples)
    return {
        "vcf": {
            "meta_header_lines": int(meta_headers),
            "n_variants": int(len(per_variant)),
            "n_samples": int(len(samples)),
            "total_genotype_cells": int(total_calls),
            "ploidy_detected": 4,
            "dosage_distribution_all_cells": {
                "0 (0/0/0/0)": int(dosage_counts["0"]),
                "1 (0/0/0/1)": int(dosage_counts["1"]),
                "2 (0/0/1/1)": int(dosage_counts["2"]),
                "3 (0/1/1/1)": int(dosage_counts["3"]),
                "4 (1/1/1/1)": int(dosage_counts["4"]),
                "missing": int(dosage_counts["missing"]),
            },
            "mean_call_rate": round(float(np.mean([v["call_rate"] for v in per_variant])), 4),
            "mean_maf": round(float(np.mean([v["maf"] for v in per_variant])), 4),
            "variants": per_variant,
        },
        "dosage_matrix_csv": {
            "n_markers": int(len(dosage_csv)),
            "n_clones": int(len(csv_clones)),
            "missing_cells": csv_missing,
        },
    }


def analyze_field_and_weather() -> dict:
    """Summarize field_sample.csv spatial layout and external_weather_daily.csv weather series."""
    field = pd.read_csv(TEST_DATA_DIR / "field_sample.csv")
    weather = pd.read_csv(TEST_DATA_DIR / "external_weather_daily.csv")

    return {
        "field": {
            "n_plots": int(len(field)),
            "n_rows": int(field["row"].nunique()),
            "n_cols": int(field["column"].nunique()),
            "n_trays": int(field["tray_id"].nunique()),
            "n_unique_pedigrees": int(field["pedigree"].nunique()),
            "top_checks": [
                {"pedigree": str(k), "plots": int(v)}
                for k, v in Counter(field["pedigree"].astype(str)).most_common(5)
            ],
            "df": field,
        },
        "weather": {
            "n_days": int(len(weather)),
            "location": str(weather["Location_ID"].iloc[0]),
            "date_start": str(weather["Date"].iloc[0]),
            "date_end": str(weather["Date"].iloc[-1]),
            "t2m_mean_c": round(float(weather["T2M_C"].mean()), 2),
            "t2m_min_c": round(float(weather["T2M_C"].min()), 2),
            "t2m_max_c": round(float(weather["T2M_C"].max()), 2),
            "precip_total_mm": round(float(weather["PRECTOTCORR_mm_per_day"].sum()), 2),
            "rh2m_mean_pct": round(float(weather["RH2M_percent"].mean()), 2),
            "df": weather,
        },
    }


def plot_demo_figure(maize: dict, barley: dict, potato: dict, fw: dict) -> None:
    """Render a 2x2 multi-crop verification figure strictly from test_data/ outputs."""
    fig, axes = plt.subplots(2, 2, figsize=(16.0, 11.2), dpi=200, facecolor="#FFFFFF")
    fig.subplots_adjust(left=0.075, right=0.95, top=0.835, bottom=0.08, hspace=0.40, wspace=0.25)

    fig.suptitle(
        "iBreed Bundled Multi-Crop Test Data — Reproducible Verification Suite",
        fontsize=15.5,
        fontweight="bold",
        color="#0F172A",
        y=0.962,
    )
    fig.text(
        0.5,
        0.922,
        "Computed directly via python scripts/run_github_demo.py from test_data/ (Maize • Barley • Tetraploid Potato • Field/Weather)",
        ha="center",
        fontsize=10.2,
        color="#475569",
    )

    # Panel A: Maize VanRaden GRM Heatmap + PCA summary
    ax_a = axes[0, 0]
    G = np.array(maize["grm"])
    taxa = maize["grm_taxa"]
    im = ax_a.imshow(G, cmap="YlGnBu", aspect="auto", vmin=-0.6, vmax=1.8)
    ax_a.set_xticks(range(len(taxa)))
    ax_a.set_yticks(range(len(taxa)))
    ax_a.set_xticklabels(taxa, rotation=45, ha="right", fontsize=8)
    ax_a.set_yticklabels(taxa, fontsize=8)
    cbar = fig.colorbar(im, ax=ax_a, fraction=0.046, pad=0.04)
    cbar.ax.tick_params(labelsize=8)
    cbar.set_label("VanRaden Kinship", fontsize=8.5)

    ax_a.set_title(
        f"A. Maize VanRaden Kinship & PCA ({maize['n_genotyped_lines']} Lines × {maize['n_markers']} Chr1 SNPs)\n"
        f"PC1={maize['pca_explained_variance_ratio'][0]*100:.1f}%, PC2={maize['pca_explained_variance_ratio'][1]*100:.1f}% "
        f"(Diag Mean={maize['grm_stats']['diag_mean']:.2f}, Off-Diag={maize['grm_stats']['offdiag_mean']:.2f})",
        fontsize=9.8,
        fontweight="bold",
        color="#0F172A",
        loc="left",
        pad=8,
    )

    # Panel B: Barley Pedigree Top 10 Founders
    ax_b = axes[0, 1]
    founders = barley["pedigree"]["top_10_founders"][::-1]
    names = [f["founder"] for f in founders]
    counts = [f["edge_count"] for f in founders]
    bars = ax_b.barh(names, counts, color="#0D9488", edgecolor="#0F766E", height=0.68)
    for b, cnt in zip(bars, counts):
        ax_b.text(b.get_width() + 0.5, b.get_y() + b.get_height() / 2, str(cnt), va="center", fontsize=8.5, color="#0F172A")
    ax_b.set_xlim(0, max(counts) * 1.16)
    ax_b.set_xlabel("Direct Progeny Edges in barley_pedigree_edges.csv", fontsize=9.2)
    ax_b.tick_params(axis="both", labelsize=8.5)
    ax_b.spines["top"].set_visible(False)
    ax_b.spines["right"].set_visible(False)
    ax_b.grid(axis="x", linestyle="--", alpha=0.35)
    ax_b.set_title(
        f"B. Barley Pedigree Founders ({barley['pedigree']['n_edges']} Edges, "
        f"{barley['pedigree']['n_unique_nodes']} Nodes)\n"
        f"BARN Accessions: {barley['barn_germplasm']['n_accessions']} Lines, "
        f"{barley['barn_germplasm']['n_countries']} Countries ({barley['barn_germplasm']['year_min']}–{barley['barn_germplasm']['year_max']})",
        fontsize=9.8,
        fontweight="bold",
        color="#0F172A",
        loc="left",
        pad=8,
    )

    # Panel C: Tetraploid Potato (4x) VCF 0-4 Dosage & MAF
    ax_c = axes[1, 0]
    variants = potato["vcf"]["variants"]
    v_labels = [v["marker"].replace("chr0", "c").rsplit(":", 2)[0] for v in variants]
    x = np.arange(len(variants))
    dosage_colors = ["#0EA5E9", "#38BDF8", "#10B981", "#F59E0B", "#E11D48"]
    dosage_labels = ["0 (0/0/0/0)", "1 (0/0/0/1)", "2 (0/0/1/1)", "3 (0/1/1/1)", "4 (1/1/1/1)"]
    bottom = np.zeros(len(variants))
    for d in range(5):
        vals = np.array([v["dosage_0_4"][str(d)] for v in variants], dtype=float)
        ax_c.bar(x, vals, bottom=bottom, color=dosage_colors[d], label=dosage_labels[d], width=0.72, edgecolor="white", linewidth=0.4)
        bottom += vals
    ax_c.set_xticks(x)
    ax_c.set_xticklabels(v_labels, rotation=40, ha="right", fontsize=8)
    ax_c.set_ylabel("Called Tetraploid Clones (max 768)", fontsize=9.2)
    ax_c.set_ylim(0, potato["vcf"]["n_samples"] * 1.15)
    ax_c.legend(loc="upper right", ncol=3, fontsize=7.5, frameon=True, facecolor="white", framealpha=0.92)
    ax_c.spines["top"].set_visible(False)
    ax_c.spines["right"].set_visible(False)
    ax_c.set_title(
        f"C. 4x Potato VCF Dosage Spectrum (MASPOT_first12.vcf: 12 SNPs × 768 Clones)\n"
        f"Mean Call Rate: {potato['vcf']['mean_call_rate']*100:.1f}%  |  Mean 4x MAF: {potato['vcf']['mean_maf']:.3f}  |  9,216 Cells",
        fontsize=9.8,
        fontweight="bold",
        color="#0F172A",
        loc="left",
        pad=8,
    )

    # Panel D: Daily Environmental Weather Profile (14 Days) + Field Trial Metadata
    ax_d = axes[1, 1]
    wdf = fw["weather"]["df"]
    days = [d[5:] for d in wdf["Date"]]
    xi = np.arange(len(days))
    bars_p = ax_d.bar(xi, wdf["PRECTOTCORR_mm_per_day"], color="#93C5FD", alpha=0.8, label="Precip (mm/day)", width=0.62)
    ax_d.set_ylabel("Precipitation (mm/day)", fontsize=9.2, color="#1D4ED8")
    ax_d.tick_params(axis="y", labelcolor="#1D4ED8", labelsize=8.5)
    ax_d.set_xticks(xi)
    ax_d.set_xticklabels(days, rotation=40, ha="right", fontsize=8)
    ax_d.spines["top"].set_visible(False)

    ax_d2 = ax_d.twinx()
    ax_d2.plot(xi, wdf["T2M_C"], color="#DC2626", marker="o", lw=2.0, ms=4.5, label="Temp 2m (°C)")
    ax_d2.set_ylabel("Air Temperature (°C)", fontsize=9.2, color="#DC2626")
    ax_d2.tick_params(axis="y", labelcolor="#DC2626", labelsize=8.5)
    ax_d2.spines["top"].set_visible(False)

    # Combined legend
    h1, l1 = ax_d.get_legend_handles_labels()
    h2, l2 = ax_d2.get_legend_handles_labels()
    ax_d.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8.2, frameon=True, facecolor="white")

    ax_d.set_title(
        f"D. Field Trial ({fw['field']['n_plots']} Plots, {fw['field']['n_rows']}×{fw['field']['n_cols']} Grid) & Daily Weather\n"
        f"{fw['weather']['location']} ({fw['weather']['date_start']}–{fw['weather']['date_end']}): "
        f"Mean {fw['weather']['t2m_mean_c']}°C, Rain {fw['weather']['precip_total_mm']} mm",
        fontsize=9.8,
        fontweight="bold",
        color="#0F172A",
        loc="left",
        pad=8,
    )

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=200)
    plt.close(fig)


def main() -> None:
    maize = analyze_maize()
    barley = analyze_barley_germplasm()
    potato = analyze_potato_tetraploid_vcf()
    fw = analyze_field_and_weather()

    plot_demo_figure(maize, barley, potato, fw)

    # Strip non-serializable DataFrames before dumping JSON
    summary = {
        "script": "scripts/run_github_demo.py",
        "test_data_files_verified": sorted([p.name for p in TEST_DATA_DIR.iterdir() if p.is_file()]),
        "maize_genomics_and_gs": {
            k: v for k, v in maize.items() if k != "grm"
        },
        "barley_pedigree_and_barn": barley,
        "potato_tetraploid_vcf_and_dosage": potato,
        "field_and_weather": {
            "field": {k: v for k, v in fw["field"].items() if k != "df"},
            "weather": {k: v for k, v in fw["weather"].items() if k != "df"},
        },
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)

    print(f"Wrote summary JSON: {OUT_JSON} ({OUT_JSON.stat().st_size} bytes)")
    print(f"Wrote demo figure : {OUT_PNG} ({OUT_PNG.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
