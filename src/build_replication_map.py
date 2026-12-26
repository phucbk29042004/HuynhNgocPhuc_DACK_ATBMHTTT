"""Step 7: Build full comparison mapping table (Paper vs Replication vs MC) and plots."""

from __future__ import annotations

import json
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.utils import ensure_dir, load_config, resolve_path, setup_logger


def _format_ci(row: pd.Series | None) -> str:
    if row is None or pd.isna(row["mean"]):
        return "-"
    return (
        f"{row['mean']:.3f} (SD={row['sd']:.3f}; "
        f"CI95_mean=[{row['ci95_mean_low']:.3f}, {row['ci95_mean_high']:.3f}]; "
        f"q=[{row['q025']:.3f}, {row['q975']:.3f}])"
    )


def build_plots(
    corr_df: pd.DataFrame,
    sem_paths_df: pd.DataFrame,
    mc_runs_df: pd.DataFrame,
    mc_summary_df: pd.DataFrame,
    cfg: dict[str, Any],
    figures_dir: Any,
) -> list[str]:
    """Generate diagnostic figures and return list of relative paths."""
    ensure_dir(figures_dir)
    created: list[str] = []

    # 1. Correlation matrix heatmap
    var_order = cfg["variables"]["order"]
    corr_mat = corr_df.set_index("variable").loc[var_order, var_order].to_numpy(dtype=float)
    fig, ax = plt.subplots(figsize=(8.2, 6.8), dpi=150)
    im = ax.imshow(corr_mat, cmap="RdBu_r", vmin=-0.7, vmax=0.7)
    ax.set_xticks(range(len(var_order)))
    ax.set_yticks(range(len(var_order)))
    ax.set_xticklabels(var_order, rotation=45, ha="right", fontsize=9)
    ax.set_yticklabels(var_order, fontsize=9)
    for i in range(len(var_order)):
        for j in range(len(var_order)):
            ax.text(j, i, f"{corr_mat[i, j]:.2f}", ha="center", va="center", fontsize=6.5, color="black")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="Pearson r")
    ax.set_title("Table 3 Correlation Matrix (McGregor et al., 2025, n=263)")
    fig.tight_layout()
    p1 = figures_dir / "table3_corr_heatmap.png"
    fig.savefig(p1)
    plt.close(fig)
    created.append(str(p1))

    # 2. Structural path standardized beta comparison (Paper vs Replication vs MC)
    paper_t6 = cfg["paper_targets"]["table6_paths"]
    ordered_effects = [
        ("H1_Awareness_to_Risk", "H1: A -> R"),
        ("H2_Awareness_to_Knowledge", "H2: A -> K"),
        ("H3_Knowledge_to_Risk", "H3: K -> R"),
        ("H4_Indirect_Awareness_Knowledge_Risk", "H4: A -> K -> R"),
        ("Age_to_Risk", "Age -> R"),
        ("Gender_to_Risk", "Gender -> R"),
        ("Age_to_Knowledge", "Age -> K"),
        ("Gender_to_Knowledge", "Gender -> K"),
    ]
    paths_map = sem_paths_df.set_index("effect")
    mc_map = mc_summary_df.set_index("metric")

    y_pos = np.arange(len(ordered_effects))
    paper_vals = [paper_t6[k]["beta"] for k, _ in ordered_effects]
    rep_vals = [float(paths_map.loc[k, "est_std"]) for k, _ in ordered_effects]
    mc_means = [float(mc_map.loc[f"{k}_std", "mean"]) for k, _ in ordered_effects]
    mc_q025 = [float(mc_map.loc[f"{k}_std", "q025"]) for k, _ in ordered_effects]
    mc_q975 = [float(mc_map.loc[f"{k}_std", "q975"]) for k, _ in ordered_effects]
    mc_err_low = [m - q for m, q in zip(mc_means, mc_q025)]
    mc_err_high = [q - m for m, q in zip(mc_means, mc_q975)]

    fig, ax = plt.subplots(figsize=(9.0, 5.4), dpi=150)
    ax.axvline(0.0, color="gray", linestyle="--", linewidth=1.0)
    ax.errorbar(
        mc_means,
        y_pos + 0.16,
        xerr=[mc_err_low, mc_err_high],
        fmt="^",
        color="#2ca02c",
        capsize=3,
        label="Monte Carlo (30 seeds: mean & 2.5-97.5% range)",
    )
    ax.scatter(rep_vals, y_pos, marker="o", s=55, color="#1f77b4", zorder=4, label="Replication (semopy ML from Cov)")
    ax.scatter(paper_vals, y_pos - 0.16, marker="s", s=55, color="#d62728", zorder=4, label="Paper (Table 6, Stata 15)")
    ax.set_yticks(y_pos)
    ax.set_yticklabels([lbl for _, lbl in ordered_effects], fontsize=9.5)
    ax.invert_yaxis()
    ax.set_xlabel("Standardized Estimate (beta)")
    ax.set_title("Table 6 Structural & Control Paths: Paper vs Approximate Replication vs Monte Carlo")
    ax.legend(loc="lower right", fontsize=8.5)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    fig.tight_layout()
    p2 = figures_dir / "structural_paths_comparison.png"
    fig.savefig(p2)
    plt.close(fig)
    created.append(str(p2))

    # 3. Monte Carlo distributions for H1-H4
    h_keys = [
        ("H1_Awareness_to_Risk", "H1: Awareness -> Risk"),
        ("H2_Awareness_to_Knowledge", "H2: Awareness -> Knowledge"),
        ("H3_Knowledge_to_Risk", "H3: Knowledge -> Risk"),
        ("H4_Indirect_Awareness_Knowledge_Risk", "H4: Indirect (A -> K -> R)"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.4), dpi=150)
    converged_mc = mc_runs_df.loc[mc_runs_df["converged"]]
    for ax, (key, title) in zip(axes.flat, h_keys):
        vals = converged_mc[f"{key}_std"].to_numpy(dtype=float)
        ax.hist(vals, bins=10, color="#6baed6", edgecolor="white", alpha=0.85)
        ax.axvline(float(paths_map.loc[key, "est_std"]), color="#1f77b4", linewidth=2.0, label="Cov Replication")
        ax.axvline(float(paper_t6[key]["beta"]), color="#d62728", linestyle="--", linewidth=2.0, label="Paper Table 6")
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("Standardized beta")
        ax.set_ylabel("Seeds (out of 30)")
        ax.legend(fontsize=7.5)
    fig.suptitle("Monte Carlo Stability Across 30 Seeds (Rounded & Clipped Likert [1, 5])", fontsize=11)
    fig.tight_layout()
    p3 = figures_dir / "mc_h1_h4_distributions.png"
    fig.savefig(p3)
    plt.close(fig)
    created.append(str(p3))

    return created


def run(cfg: dict[str, Any] | None = None) -> tuple[pd.DataFrame, str]:
    """Generate complete replication mapping CSV, Markdown report, and figures."""
    if cfg is None:
        cfg = load_config()
    results_dir = ensure_dir(resolve_path(cfg, "results_dir"))
    logger = setup_logger("build_replication_map", results_dir / "build_replication_map.log")

    with (results_dir / "sem_fit_stats.json").open("r", encoding="utf-8") as f:
        sem_json = json.load(f)
    sem_paths_df = pd.read_csv(results_dir / "sem_structural_paths.csv")
    alpha_df = pd.read_csv(results_dir / "alpha_results.csv")
    mc_summary_df = pd.read_csv(results_dir / "mc_summary.csv")
    mc_runs_df = pd.read_csv(results_dir / "mc_runs.csv")
    corr_df = pd.read_csv(resolve_path(cfg, "table3_corr"))

    fit_sum = sem_json["fit_summary"]
    t5 = cfg["paper_targets"]["table5_fit"]
    t6 = cfg["paper_targets"]["table6_paths"]

    mc_map = {r["metric"]: r for _, r in mc_summary_df.iterrows()}
    paths_map = sem_paths_df.set_index("effect")
    alpha_map = alpha_df.set_index("construct")

    rows: list[dict[str, Any]] = []

    # Table 5 fit indices
    t5_items = [
        ("Table 5 (Fit)", "Chi-square (MS)", t5["chi2"], fit_sum["chi2"], "chi2",
         f"semopy uses N*F_ML; (N-1)*F_ML={fit_sum['chi2_n_minus_1_alt']:.3f} (p={fit_sum['p_chi2_n_minus_1_alt']:.3f})."),
        ("Table 5 (Fit)", "df", t5["df"], fit_sum["df"], None,
         "Verified: 66 moments - 30 active free parameters = 36."),
        ("Table 5 (Fit)", "p > Chi-square", t5["p_chi2"], fit_sum["p_chi2"], "p_chi2",
         "Note: paper's own Chi2=42.910, df=36 has exact p=0.199."),
        ("Table 5 (Fit)", "RMSEA", t5["rmsea"], fit_sum["rmsea"], "rmsea",
         "Both well below 0.05 threshold."),
        ("Table 5 (Fit)", "PCLOSE", t5["pclose"], fit_sum["pclose"], "pclose",
         "Computed via non-central chi2 with ncp=(N-1)*df*0.05^2."),
        ("Table 5 (Fit)", "CFI", t5["cfi"], fit_sum["cfi"], "cfi",
         "Both > 0.95 acceptable cutoff."),
        ("Table 5 (Fit)", "TLI (Table 5)", t5["tli_table"], fit_sum["tli"], "tli",
         "Paper Table 5 reports 0.983; page 8 prose prints 0.989 (internal contradiction)."),
        ("Table 5 (Fit)", "TLI (p. 8 prose)", t5["tli_text"], fit_sum["tli"], "tli",
         "Page 8 prose likely copied CFI value (0.989) into TLI."),
    ]
    for cat, qty, p_val, r_val, mc_key, remark in t5_items:
        rows.append(
            {
                "category": cat,
                "quantity": qty,
                "paper": p_val,
                "replication": round(float(r_val), 4) if isinstance(r_val, float) else r_val,
                "abs_diff": round(abs(float(p_val) - float(r_val)), 4),
                "monte_carlo_summary": _format_ci(mc_map.get(mc_key)) if mc_key else "-",
                "remark": remark,
            }
        )

    # Table 6 paths (beta and p-value)
    t6_meta = [
        ("H1_Awareness_to_Risk", "H1: Awareness -> Risk (beta)", "H1_Awareness_to_Risk_std",
         "Same conclusion (Rejected, p >= 0.05), but sign flips from -0.085 to +0.1147."),
        ("H2_Awareness_to_Knowledge", "H2: Awareness -> Knowledge (beta)", "H2_Awareness_to_Knowledge_std",
         "Same positive sign, but smaller beta (0.1188 vs 0.181) and NOT significant at alpha=0.05 (p=0.1311 vs 0.016)."),
        ("H3_Knowledge_to_Risk", "H3: Knowledge -> Risk (beta)", "H3_Knowledge_to_Risk_std",
         "Matches paper: positive medium beta (0.2971 vs 0.336) and strongly significant (p < 0.001)."),
        ("H4_Indirect_Awareness_Knowledge_Risk", "H4: Indirect A -> K -> R (beta)", "H4_Indirect_Awareness_Knowledge_Risk_std",
         "Smaller positive indirect beta (0.0353 vs 0.067) and NOT significant (p=0.1657 vs 0.048); note paper 0.181*0.336=0.0608 != 0.067."),
        ("Age_to_Risk", "Control: Age -> Risk (beta)", "Age_to_Risk_std",
         "Matches paper: positive and significant (0.2101, p=0.0027 vs 0.178, p=0.016)."),
        ("Gender_to_Risk", "Control: Gender -> Risk (beta)", "Gender_to_Risk_std",
         "Sign flips (+0.034 vs -0.1265), matching negative r(Gender, R1/R2) in Table 3; both p > 0.05."),
        ("Age_to_Knowledge", "Control: Age -> Knowledge (beta)", "Age_to_Knowledge_std",
         "Matches paper: positive and strongly significant (0.2491, p=0.0004 vs 0.283, p=0.000)."),
        ("Gender_to_Knowledge", "Control: Gender -> Knowledge (beta)", "Gender_to_Knowledge_std",
         "MAJOR DEVIATION: Table 3 corr(Gender, K1/K2) are +0.019/+0.021, yielding near-zero beta (-0.0032, p=0.9643) vs paper's -0.139 (p=0.042)."),
    ]
    for key, label, mc_key, remark in t6_meta:
        p_beta = float(t6[key]["beta"])
        p_pval = float(t6[key]["p"])
        r_beta = float(paths_map.loc[key, "est_std"])
        r_p_std = float(paths_map.loc[key, "p_std_delta"])
        r_p_unstd = float(paths_map.loc[key, "p_unstd"])
        rows.append(
            {
                "category": "Table 6 (Path beta)",
                "quantity": label,
                "paper": p_beta,
                "replication": round(r_beta, 4),
                "abs_diff": round(abs(p_beta - r_beta), 4),
                "monte_carlo_summary": _format_ci(mc_map.get(mc_key)),
                "remark": remark,
            }
        )
        rows.append(
            {
                "category": "Table 6 (p-value)",
                "quantity": label.replace("(beta)", "(p-value)"),
                "paper": p_pval,
                "replication": round(r_p_std, 4),
                "abs_diff": round(abs(p_pval - r_p_std), 4),
                "monte_carlo_summary": _format_ci(mc_map.get(mc_key.replace("_std", "_p_std"))),
                "remark": f"Delta std p={r_p_std:.4f}; unstd p={r_p_unstd:.4f}.",
            }
        )

    # Cronbach's alpha
    alpha_items = [
        ("Awareness", "Cronbach alpha: Awareness (4 items)", 0.78),
        ("Risk", "Cronbach alpha: Risk (3 items)", 0.74),
        ("Knowledge", "Cronbach alpha: Knowledge (2 items)", 0.69),
    ]
    for cname, label, p_alpha in alpha_items:
        r_std = float(alpha_map.loc[cname, "alpha_standardized"])
        r_raw = float(alpha_map.loc[cname, "alpha_raw_cov"])
        rows.append(
            {
                "category": "Reliability (p. 8)",
                "quantity": label,
                "paper": p_alpha,
                "replication": round(r_std, 4),
                "abs_diff": round(abs(p_alpha - r_std), 4),
                "monte_carlo_summary": "-",
                "remark": f"Paper text mislabels all three (0.78, 0.74, 0.69) as 'knowledge construct'. Unstd raw alpha={r_raw:.4f}.",
            }
        )

    map_df = pd.DataFrame(rows)
    map_df.to_csv(results_dir / "replication_map.csv", index=False)

    # Build plots
    figures_dir = results_dir / "figures"
    plot_paths = build_plots(corr_df, sem_paths_df, mc_runs_df, mc_summary_df, cfg, figures_dir)

    # Build markdown report table
    md_lines = [
        "# Bảng ánh xạ đối chiếu kết quả (Replication Map)",
        "",
        "> **Phạm vi:** Tái lập xấp xỉ từ thống kê tóm tắt ở Bảng 3 (`n = 263`) bằng Python `semopy` (`MLW`), đối chiếu với Bảng 5, Bảng 6 và Cronbach's alpha của McGregor et al. (2025). Không chỉnh sửa mô hình hay dữ liệu sau khi chạy.",
        "",
        "| Nhóm | Chỉ số / Đường dẫn | Paper | Của ta (`semopy`) | Độ lệch tuyệt đối | Monte Carlo (30 seeds: mean, SD, CI95_mean, q2.5-97.5%) | Nhận xét |",
        "|---|---|---:|---:|---:|---|---|",
    ]
    for _, r in map_df.iterrows():
        md_lines.append(
            f"| {r['category']} | {r['quantity']} | {r['paper']} | {r['replication']} | {r['abs_diff']} | {r['monte_carlo_summary']} | {r['remark']} |"
        )
    md_lines.extend(
        [
            "",
            "## Hình ảnh chẩn đoán",
            "- `results/figures/table3_corr_heatmap.png`",
            "- `results/figures/structural_paths_comparison.png`",
            "- `results/figures/mc_h1_h4_distributions.png`",
        ]
    )
    md_text = "\n".join(md_lines) + "\n"
    (results_dir / "replication_map.md").write_text(md_text, encoding="utf-8")

    logger.info("Saved replication_map.csv, replication_map.md, and %d figures: %s", len(plot_paths), plot_paths)
    return map_df, md_text


if __name__ == "__main__":
    run()

