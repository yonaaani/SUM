"""Visualizations: boxplot, scatter (expected vs actual), correlation heatmap."""
import argparse
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def load_all_results(results_dir: str) -> pd.DataFrame:
    dfs = []
    for f in Path(results_dir).glob("*_scores.csv"):
        df = pd.read_csv(f)
        df["ui"] = f.stem.replace("_scores", "")
        dfs.append(df)
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()


def boxplot_by_element(df: pd.DataFrame, output: str) -> None:
    df = df.copy()
    df["element_type"] = df["name"].apply(_element_category)
    order = ["logo", "navigation", "search", "cta", "hero", "content", "sidebar", "footer", "other"]
    df = df[df["element_type"].isin(order)]

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    sns.boxplot(data=df, x="element_type", y="score", order=order, ax=axes[0])
    axes[0].set_title("Attention Score (% of total) by element type")
    axes[0].set_xlabel("Element type")
    axes[0].set_ylabel("Score (%)")
    axes[0].tick_params(axis="x", rotation=30)

    sns.boxplot(data=df, x="element_type", y="density", order=order, ax=axes[1])
    axes[1].axhline(1.0, color="gray", linestyle="--", alpha=0.5, label="Average density")
    axes[1].set_title("Attention Density (mean ROI / mean image) by element type")
    axes[1].set_xlabel("Element type")
    axes[1].set_ylabel("Density (×)")
    axes[1].tick_params(axis="x", rotation=30)
    axes[1].legend()

    plt.tight_layout()
    plt.savefig(output, dpi=120)
    plt.close()
    print(f"Saved: {output}")


def _element_category(name: str) -> str:
    n = name.lower()
    if "logo" in n:
        return "logo"
    if "nav" in n or "menu" in n or "tabs" in n or "category" in n or "filter" in n:
        return "navigation"
    if "search" in n:
        return "search"
    if "cta" in n or "btn" in n or "button" in n or "signup" in n or "signin" in n or "login" in n or "subscribe" in n or "register" in n or "buy" in n or "start" in n or "get_" in n:
        return "cta"
    if "hero" in n or "headline" in n or "subtitle" in n or "subtext" in n or "main_" in n or "model_" in n or "headline" in n:
        return "hero"
    if "content" in n or "grid" in n or "list" in n or "stories" in n or "section" in n or "image" in n or "gallery" in n or "row" in n or "card" in n or "post" in n or "promo" in n or "trending" in n or "popular" in n or "recommend" in n:
        return "content"
    if "sidebar" in n or "left_" in n or "right_" in n or "side_" in n:
        return "sidebar"
    if "footer" in n:
        return "footer"
    return "other"


def scatter_expected_vs_actual(df: pd.DataFrame, output: str) -> None:
    df = df.copy()
    df = df[df["expected"].isin(["high", "medium", "low"])]
    order = ["low", "medium", "high"]

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    sns.boxplot(data=df, x="expected", y="score", order=order, ax=axes[0])
    sns.stripplot(data=df, x="expected", y="score", order=order, color="black", alpha=0.4, size=3, ax=axes[0])
    axes[0].set_title("Score (% of total) vs Expected level")
    axes[0].set_xlabel("Expected attention")
    axes[0].set_ylabel("Score (%)")

    sns.boxplot(data=df, x="expected", y="density", order=order, ax=axes[1])
    sns.stripplot(data=df, x="expected", y="density", order=order, color="black", alpha=0.4, size=3, ax=axes[1])
    axes[1].axhline(1.0, color="gray", linestyle="--", alpha=0.5)
    axes[1].set_title("Density (×) vs Expected level")
    axes[1].set_xlabel("Expected attention")
    axes[1].set_ylabel("Density (×)")

    plt.tight_layout()
    plt.savefig(output, dpi=120)
    plt.close()
    print(f"Saved: {output}")


def position_correlation(df: pd.DataFrame, output: str) -> None:
    df = df.copy()
    df["cx"] = (df["x1"] + df["x2"]) / 2
    df["cy"] = (df["y1"] + df["y2"]) / 2
    df["area"] = (df["x2"] - df["x1"]) * (df["y2"] - df["y1"])
    corr = df[["cx", "cy", "area", "score", "density"]].corr()

    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(corr, annot=True, fmt=".2f", ax=ax, cmap="coolwarm", center=0, vmin=-1, vmax=1)
    ax.set_title("Position / Area vs Score & Density correlation")
    plt.tight_layout()
    plt.savefig(output, dpi=120)
    plt.close()
    print(f"Saved: {output}")


def aggregate_summary(df: pd.DataFrame, output: str) -> None:
    df.to_csv(output, index=False)
    print(f"Saved combined CSV: {output}  ({len(df)} rows from {df['ui'].nunique()} UIs)")


def match_rate_table(df: pd.DataFrame, output: str) -> None:
    df = df[df["expected"].isin(["high", "medium", "low"])].copy()
    rate_score = df.groupby("expected")["match"].apply(lambda s: (s == "OK").mean() * 100).round(1)
    rate_dens = df.groupby("expected")["match_density"].apply(lambda s: (s == "OK").mean() * 100).round(1)
    summary = pd.DataFrame({"score_match_%": rate_score, "density_match_%": rate_dens})
    summary = summary.reindex(["low", "medium", "high"])
    summary.to_csv(output)
    print(f"Saved match-rate table: {output}")
    print(summary)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", default="data/results")
    parser.add_argument("--output_dir", default="data/results")
    args = parser.parse_args()

    df = load_all_results(args.results)
    if df.empty:
        print("No results found.")
        return

    out = Path(args.output_dir)
    boxplot_by_element(df, str(out / "boxplot_elements.png"))
    scatter_expected_vs_actual(df, str(out / "scatter_expected_vs_actual.png"))
    position_correlation(df, str(out / "position_correlation.png"))
    aggregate_summary(df, str(out / "all_scores_combined.csv"))
    match_rate_table(df, str(out / "match_rate_summary.csv"))
    model_comparison(out)


def model_comparison(output_dir: Path) -> None:
    """Порівняння SUM vs MSI-Net: bar chart з метриками AUC, NSS, CC, SIM."""
    import numpy as np

    sum_csv = output_dir / "verification_sum.csv"
    msinet_csv = output_dir / "verification_msinet.csv"
    if not sum_csv.exists() or not msinet_csv.exists():
        print("Skipping model_comparison: verification CSVs not found.")
        return

    sum_df = pd.read_csv(sum_csv)
    msinet_df = pd.read_csv(msinet_csv)

    metrics = ["auc", "nss", "cc", "sim"]
    labels = ["AUC", "NSS", "CC", "SIM"]

    sum_means = [sum_df[m].mean() for m in metrics]
    sum_stds = [sum_df[m].std() for m in metrics]
    msinet_means = [msinet_df[m].mean() for m in metrics]
    msinet_stds = [msinet_df[m].std() for m in metrics]

    x = np.arange(len(metrics))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8, 5))
    bars1 = ax.bar(x - width/2, sum_means, width, yerr=sum_stds, capsize=4,
                   label="SUM (UI-specific)", color="#2196F3", alpha=0.85)
    bars2 = ax.bar(x + width/2, msinet_means, width, yerr=msinet_stds, capsize=4,
                   label="MSI-Net (general)", color="#FF9800", alpha=0.85)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=12)
    ax.set_ylabel("Score", fontsize=11)
    ax.set_title("SUM vs MSI-Net на UEyes UI-зображеннях (N=30)", fontsize=13)
    ax.legend(fontsize=11)
    ax.set_ylim(0, 1.1)
    ax.axhline(0.8, color="gray", linestyle="--", linewidth=0.8, label="AUC threshold 0.80")

    for bar in bars1:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 0.02, f"{h:.3f}", ha="center", fontsize=9)
    for bar in bars2:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 0.02, f"{h:.3f}", ha="center", fontsize=9)

    plt.tight_layout()
    out_path = str(output_dir / "model_comparison.png")
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
