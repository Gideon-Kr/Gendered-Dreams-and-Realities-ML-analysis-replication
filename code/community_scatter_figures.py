
#<%REGION File header%>
#=============================================================================
# File      : community_scatter_figures.py
# Author    : Gideon Kruseman (info@gkruseman.nl)
# Version   : 0.4.0
# Date      : 2026-12-14
# Change log:
#        Date     : 2026-12-14
#        Version  : 0.4.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : figC13 split into two figures (Gideon's request,
#                    2026-12-14): figC13a_metric_patterns_correlations.png
#                    (clustered Spearman heatmap of the community metrics)
#                    and figC13b_metric_patterns_pca.png (PCA biplot of the
#                    communities with country legend). The combined
#                    figC13_metric_patterns.png is no longer written.
#                    figC13 returns a list of both paths; main() extends
#                    the written list for list returns. No other function
#                    or figure touched.
#        Date     : 2026-12-01
#        Version  : 0.3.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : figC11 bug fix + figC12 replaced by figC13.
#                    figC11 FIX: v0.2.0 built the composition column
#                    names with a doubled asp_ prefix (asp_female_asp_
#                    asp_non) while the master analysis table uses
#                    asp_female_asp_non, so both panels rendered
#                    "column not found" (the v0.2.0 synthetic shared
#                    the same wrong names, hiding the bug).
#                    figC12 REMOVED: the pooled typology is 2 PCA
#                    clusters with ARI(cluster, country) = 0.03 on
#                    the real data (no country structure, little to
#                    discuss); replaced rather than kept.
#                    figC13 ADDED (pattern detection in the
#                    community-level METRICS, not in communities):
#                    panel A = hierarchically clustered Spearman
#                    correlation heatmap of the community-level
#                    metrics (average linkage on 1 - rho; shows
#                    which metric families co-vary across
#                    communities); panel B = PCA biplot of the
#                    communities (dots colored by country, top-10
#                    metric loading arrows, variance explained on
#                    the axes; median-imputed, z-scored metrics).
#                    Metrics auto-selected: numeric columns with >=
#                    40% coverage and >= 3 distinct values, counts
#                    and support columns excluded.
#        Date     : 2026-12-01
#        Version  : 0.2.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : two new figures for the expert discussion.
#                    figC11: aspiration composition per community
#                    (stacked shares of the six canonical aspiration
#                    types, women and men, communities sorted by
#                    country; empty cells are zero-shares, rows with
#                    no aspiration fragments are excluded and the
#                    panel annotates the covered n).
#                    figC12: typology maps (pooled / women / men)
#                    from outputs\typology_ml\community_typology*.csv
#                    with dots colored by country and cluster
#                    centroids marked; per-panel annotations answer
#                    "do communities cluster by country?": adjusted
#                    Rand index between cluster and country labels
#                    plus cluster country-purity.
#                    Master-analysis merge extended to the
#                    asp_<gender>_asp_* composition columns.
#        Date     : 2026-12-01
#        Version  : 0.1.1
#        Author   : Gideon Kruseman / Vibe
#        Changes  : fix - the official-score axis candidates now also
#                    accept the plain column names used by the project's
#                    lopez_official_scores.csv (gender_climate,
#                    opportunity, connectivity); v0.1.0 looked only for
#                    lopez_*/off_* prefixed names, so on the real data
#                    every official-axis panel rendered "column not
#                    found" (figC10 was unaffected: no official axis).
#                    Also, when no axis candidate is present the panel
#                    annotation now says "official axis column" instead
#                    of a blank/None name. scipy ConstantInputWarning on
#                    constant panels is now suppressed (annotation
#                    already skips undefined rho).
#        Date     : 2026-12-01
#        Version  : 0.1.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : initial draft. Expert-discussion figure suite for the
#                    GDR analysis layer: every figure shows communities as
#                    dots, colored by country, on the key result planes of
#                    the analysis. Ten figures (figC01..figC10): women's
#                    and men's norm indices vs the official gender
#                    climate; gender-difference series; gap outcomes;
#                    aspiration outcomes; the pre-registered validation
#                    pair; the men's-axis (connectivity) mirror; the
#                    pre-specified climate-gap quadrant figures; fragment
#                    support diagnostics; and female-vs-male within-
#                    community agreement scatters. Each panel annotates
#                    its Spearman rho/p/n computed on the fly, missing
#                    columns degrade gracefully (annotated, never crash),
#                    and the input tables are auto-detected. Read-only
#                    towards the pipeline outputs; changes no pipeline
#                    files.
r"""
Expert-discussion figure suite: communities as dots, colored by country.
Complements the results-memo figures with a discussion-ready visual
language: one dot = one community, consistent country colors across all
figures, per-panel Spearman annotations.
"""
#        Remarks   :
r"""
Run as:
    python scripts\community_scatter_figures.py --project-dir C:\QDP_projects\GDR_Analysis_20261129
Writes: <project>\Documentation\Results\figures\figC01..figC13 (.png)
Requires: pandas, numpy, matplotlib, scipy (qdpenv).
"""

#! <%GTREE 0 Documentation%>
#! <%GTREE 0.1 purpose%>
# Generate the expert-discussion community-dots figure suite from the
# live analysis outputs (memo index table + official scores + master
# analysis table for the aspiration-beyond columns).

#! <%GTREE 0.2 requirements%>
# Python 3, pandas, numpy, matplotlib, scipy.

#! <%GTREE 0.3 datainput%>
#! <%GTREE 0.3.1 Configuration Files%>
# None (standalone; --project-dir only).

#! <%GTREE 0.3.2 Data files%>
# <project>\**\community_master_table.csv         (memo index table, auto-detected)
# <project>\input_data\lopez_official_scores.csv  (official scores, auto-detected)
# <project>\**\community_analysis_conservative.csv (asp_beyond + asp_<gender>_asp_* composition, optional)

#! <%GTREE 0.4 output%>
# <project>\Documentation\Results\figures\figC01_women_norms_vs_climate.png
# <project>\Documentation\Results\figures\figC02_men_norms_vs_climate.png
# <project>\Documentation\Results\figures\figC03_gender_differences_vs_climate.png
# <project>\Documentation\Results\figures\figC04_gap_outcomes_vs_climate.png
# <project>\Documentation\Results\figures\figC05_aspirations_vs_climate.png
# <project>\Documentation\Results\figures\figC06_validation_pair.png
# <project>\Documentation\Results\figures\figC07_mens_axis_connectivity.png
# <project>\Documentation\Results\figures\figC08_climate_gap_quadrants.png
# <project>\Documentation\Results\figures\figC09_support_diagnostics.png
# <project>\Documentation\Results\figures\figC10_female_male_agreement.png
# <project>\Documentation\Results\figures\figC11_aspiration_composition.png
# <project>\Documentation\Results\figures\figC13a_metric_patterns_correlations.png
# <project>\Documentation\Results\figures\figC13b_metric_patterns_pca.png

#! <%GTREE 0.5 code structure%>
# - detect/resolve inputs (auto-detect paths; resolve axis columns by candidate names)
# - build the analysis frame (memo table + official scores, collision-safe merge)
# - country palette + shared legend helper
# - draw_panel: one community-dots panel (Spearman annotation, optional
#   quadrant lines, optional 45-degree line)
# - figC01..figC11 + figC13 builders (each robust to missing columns/inputs)
# - main: orchestrates; per-figure try/except so one failure never kills the suite

#=============================================================================
#<%/REGION File header%>
#! <%GTREE 1 initialization%>
#! <%GTREE 1.1 import libraries%>
import argparse
import sys
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

try:
    from scipy.stats import spearmanr
    HAS_SCIPY = True
except ImportError:  # pragma: no cover
    HAS_SCIPY = False

try:
    from scipy.cluster.hierarchy import leaves_list, linkage
    from scipy.spatial.distance import squareform
    HAS_HIER = True
except ImportError:  # pragma: no cover
    HAS_HIER = False

#! <%GTREE 1.2 Setup Python path%>
# (standalone script; no local components to import)

#! <%GTREE 1.3 import local components%>
# (none)

#! <%GTREE 1.4 set-up logging%>
# Print-based progress reporting (one-off memo figure script).

#! <%GTREE 1.5 load configuration%>
# (no config; --project-dir only)

#! <%GTREE 1.6 manage warnings%>
# Matplotlib Agg backend; no interactive warnings expected.

#! <%GTREE 2 functions%>

X_AXES = {
    "climate": ["lopez_gender_climate", "off_gender_climate", "gender_climate"],
    "opportunity": ["lopez_opportunity", "off_opportunity", "opportunity"],
    "connectivity": ["lopez_connectivity", "off_connectivity", "connectivity"],
}

SUPPORT_CANDIDATES = ["n_fragments", "n_fragments_total", "support_total",
                      "n_fragments_pooled", "n_norm_fragments"]

ASP_TYPES = [("asp_non", "ASP_NON"),
             ("asp_trad", "ASP_TRAD"),
             ("asp_mod", "ASP_MOD"),
             ("asp_col", "ASP_COL"),
             ("asp_buss", "ASP_BUSS"),
             ("asp_unsp", "ASP_UNSP")]


def detect_file(project, patterns, what):
    """Auto-detect an input file; skip inclusive/floor5 variants."""
    for pat in patterns:
        hits = sorted(project.glob(pat))
        hits = [h for h in hits
                if ("inclusive" not in h.name and "floor5" not in h.name)]
        if hits:
            if len(hits) > 1:
                print(f"  note: multiple candidates for {what}; using {hits[0]}")
            return hits[0]
    return None


def resolve_column(df, candidates):
    """Return the first candidate column present in df, else None."""
    for c in candidates:
        if c in df.columns:
            return c
    return None


def build_analysis_frame(project):
    """Detect, load and merge the analysis frame (memo table + official scores)."""
    memo_path = detect_file(project,
                            ["outputs/**/community_master_table.csv",
                             "**/community_master_table.csv"],
                            "memo index table")
    if memo_path is None:
        raise FileNotFoundError("community_master_table.csv not found under the project dir")
    print(f"memo index table   : {memo_path}")
    memo = pd.read_csv(memo_path)
    if "community_code" not in memo.columns:
        raise ValueError(f"{memo_path} has no community_code column")

    off_path = detect_file(project,
                           ["input_data/lopez_official_scores.csv",
                            "**/lopez_official_scores.csv"],
                           "official scores")
    if off_path is None:
        raise FileNotFoundError("lopez_official_scores.csv not found under the project dir")
    print(f"official scores    : {off_path}")
    off = pd.read_csv(off_path)
    overlap = [c for c in off.columns if c != "community_code" and c in memo.columns]
    if overlap:
        print(f"  dropping official-score columns already in memo table: {overlap}")
    off = off.drop(columns=overlap)
    df = memo.merge(off, on="community_code", how="inner")
    print(f"merged communities  : {len(df)}")

    master_path = detect_file(project,
                              ["outputs/**/community_analysis_conservative.csv",
                               "**/community_analysis_conservative.csv"],
                              "master analysis table (asp_beyond)")
    if master_path is not None:
        print(f"master analysis     : {master_path}")
        master = pd.read_csv(master_path)
        keep = [c for c in master.columns
                if c in ("community_code",)
                or c.startswith("asp_beyond")
                or c.startswith("asp_female_asp_")
                or c.startswith("asp_male_asp_")]
        master = master[keep]
        overlap2 = [c for c in master.columns if c != "community_code" and c in df.columns]
        master = master.drop(columns=overlap2)
        df = df.merge(master, on="community_code", how="left")
    else:
        print("master analysis     : not found (asp_beyond panels will be skipped)")

    return df


def country_palette(df):
    """Fixed, sorted country palette + legend handles."""
    countries = sorted(df["country"].dropna().unique())
    cmap = plt.get_cmap("tab20")
    colors = {c: cmap(i % 20) for i, c in enumerate(countries)}
    counts = df["country"].value_counts()
    handles = [Line2D([0], [0], marker="o", color="none",
                      markerfacecolor=colors[c], markeredgecolor="#333333",
                      markersize=7, label=f"{c} ({counts.get(c, 0)})")
               for c in countries]
    return colors, handles


def draw_panel(ax, df, xcol, ycol, title, ylabel, colors, support_col,
               size_scale=True, quadrant=False, diag45=False):
    """Draw one community-dots panel. Returns the number of dots drawn."""
    ax.set_title(title, fontsize=9)
    if xcol is None or ycol is None or xcol not in df.columns or ycol not in df.columns:
        missing = ycol if (ycol is not None and ycol not in df.columns) else xcol
        if missing is None:
            missing = "official axis column (no candidate found)"
        ax.text(0.5, 0.5, f"column not found:\n{missing}",
                ha="center", va="center", transform=ax.transAxes,
                fontsize=9, color="#999999")
        ax.set_xticks([])
        ax.set_yticks([])
        print(f"  warning: panel '{title}' skipped (missing column: {missing})")
        return 0

    sub = df[[xcol, ycol] + ([support_col] if support_col else [])].dropna()
    n = len(sub)
    if n == 0:
        ax.text(0.5, 0.5, "no complete cases", ha="center", va="center",
                transform=ax.transAxes, fontsize=9, color="#999999")
        return 0

    if support_col and size_scale and sub[support_col].max() > sub[support_col].min():
        s = 18 + 90 * (sub[support_col] / sub[support_col].max())
    else:
        s = 55
    ax.scatter(sub[xcol], sub[ycol], s=s, c=[colors.get(c, "#7f7f7f")
                                             for c in sub.index.map(df["country"])],
               edgecolor="#333333", lw=0.4, alpha=0.9, zorder=3)
    ax.axhline(np.nanmedian(sub[ycol]), color="#aaaaaa", lw=0.7, ls="--", zorder=1)
    ax.axvline(np.nanmedian(sub[xcol]), color="#aaaaaa", lw=0.7, ls="--", zorder=1)

    if quadrant:
        xm, ym = np.nanmedian(sub[xcol]), np.nanmedian(sub[ycol])
        corners = [((0.03, 0.96), f"x < median | y > median"),
                   ((0.97, 0.96), f"x > median | y > median"),
                   ((0.03, 0.04), f"x < median | y < median"),
                   ((0.97, 0.04), f"x > median | y < median")]
        for (fx, fy), txt in corners:
            ax.text(fx, fy, txt, transform=ax.transAxes, fontsize=6.5,
                    color="#888888", ha="left" if fx < 0.5 else "right",
                    va="top" if fy > 0.5 else "bottom")

    if diag45:
        lo = min(sub[xcol].min(), sub[ycol].min())
        hi = max(sub[xcol].max(), sub[ycol].max())
        ax.plot([lo, hi], [lo, hi], ls="--", color="#999999", lw=0.8, zorder=2)

    if HAS_SCIPY and n >= 5:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            rho, p = spearmanr(sub[xcol], sub[ycol])
        if np.isfinite(rho):
            p_txt = f"{p:.1e}" if p < 0.001 else f"{p:.3f}"
            ax.text(0.03, 0.11, f"Spearman rho={rho:+.2f}, p={p_txt}, n={n}",
                    transform=ax.transAxes, fontsize=7, color="#333333")
    else:
        ax.text(0.03, 0.11, f"n={n}", transform=ax.transAxes, fontsize=7,
                color="#333333")
    ax.set_xlabel(xlabel_for(xcol), fontsize=8)
    ax.set_ylabel(ylabel, fontsize=8)
    ax.tick_params(labelsize=7)
    return n


def xlabel_for(xcol):
    return {"lopez_gender_climate": "Official gender climate",
            "off_gender_climate": "Official gender climate",
            "gender_climate": "Official gender climate",
            "lopez_opportunity": "Official opportunity",
            "off_opportunity": "Official opportunity",
            "opportunity": "Official opportunity",
            "lopez_connectivity": "Official connectivity",
            "off_connectivity": "Official connectivity",
            "connectivity": "Official connectivity"}.get(xcol, xcol)


def finish_figure(fig, out_dir, name, handles, n_cols_legend=6):
    fig.tight_layout(rect=(0, 0.10, 1, 1))
    fig.legend(handles=handles, loc="lower center", ncol=min(n_cols_legend, len(handles)),
               fontsize=7, frameon=False, title="country (number of communities)",
               title_fontsize=7)
    path = out_dir / name
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


def figC01_02(df, out_dir, colors, handles, support_col, gender, fname):
    xcol = resolve_column(df, X_AXES["climate"])
    panels = [("shrunk_restrictive_share_" + gender,
               f"Restrictive norm share ({gender})"),
              ("norm_rigidity_" + gender,
               f"Norm rigidity ({gender})"),
              ("norm_prevalence_" + gender,
               f"Norm prevalence ({gender})")]
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.4), sharex=True)
    for ax, (ycol, label) in zip(axes, panels):
        draw_panel(ax, df, xcol, ycol, f"{label} vs gender climate", label,
                   colors, support_col)
    return finish_figure(fig, out_dir, fname, handles)


def figC03(df, out_dir, colors, handles, support_col):
    xcol = resolve_column(df, X_AXES["climate"])
    panels = [("restrictive_share_gender_difference", "Restrictive share (F-M)"),
              ("egalitarian_share_gender_difference", "Egalitarian share (F-M)"),
              ("norm_endorsement_gender_difference", "Norm endorsement (F-M)")]
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.4), sharex=True)
    for ax, (ycol, label) in zip(axes, panels):
        draw_panel(ax, df, xcol, ycol, f"{label} vs gender climate", label,
                   colors, support_col)
    return finish_figure(fig, out_dir,
                         "figC03_gender_differences_vs_climate.png", handles)


def figC04(df, out_dir, colors, handles, support_col):
    xcol = resolve_column(df, X_AXES["climate"])
    panels = [("mean_gap_severity_female", "Mean gap severity (women)"),
              ("mean_gap_severity_male", "Mean gap severity (men)"),
              ("gap_intensity", "Gap intensity (community)"),
              ("gap_intensity_male", "Gap intensity (men)")]
    fig, axes = plt.subplots(1, 4, figsize=(16.5, 4.4), sharex=True)
    for ax, (ycol, label) in zip(axes, panels):
        draw_panel(ax, df, xcol, ycol, f"{label} vs gender climate", label,
                   colors, support_col)
    return finish_figure(fig, out_dir,
                         "figC04_gap_outcomes_vs_climate.png", handles, n_cols_legend=11)


def figC05(df, out_dir, colors, handles, support_col):
    xcol = resolve_column(df, X_AXES["climate"])
    panels = [("asp_beyond_female", "Beyond-traditional aspirations (women)"),
              ("asp_beyond_male", "Beyond-traditional aspirations (men)"),
              ("shrunk_aspiration_share", "Aspiration share (community)"),
              ("shrunk_aspiration_share_female", "Aspiration share (women)")]
    fig, axes = plt.subplots(1, 4, figsize=(16.5, 4.4), sharex=True)
    for ax, (ycol, label) in zip(axes, panels):
        draw_panel(ax, df, xcol, ycol, f"{label} vs gender climate", label,
                   colors, support_col)
    return finish_figure(fig, out_dir,
                         "figC05_aspirations_vs_climate.png", handles, n_cols_legend=11)


def figC06(df, out_dir, colors, handles, support_col):
    xcol = resolve_column(df, X_AXES["climate"])
    panels = [("shrunk_restrictive_share_female", "Restrictive share (women)"),
              ("shrunk_restrictive_share_male", "Restrictive share (men)"),
              ("norm_rigidity_female", "Norm rigidity (women)")]
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.4), sharex=True)
    for ax, (ycol, label) in zip(axes, panels):
        draw_panel(ax, df, xcol, ycol, f"{label} vs gender climate", label,
                   colors, support_col)
    return finish_figure(fig, out_dir, "figC06_validation_pair.png", handles)


def figC07(df, out_dir, colors, handles, support_col):
    con = resolve_column(df, X_AXES["connectivity"])
    cli = resolve_column(df, X_AXES["climate"])
    panels = [(cli, "shrunk_egalitarian_share_male",
               "Men's egalitarian share vs gender climate", "Egalitarian share (men)"),
              (con, "shrunk_egalitarian_share_male",
               "Men's egalitarian share vs connectivity", "Egalitarian share (men)"),
              (con, "norm_endorsement_male",
               "Men's norm endorsement vs connectivity", "Norm endorsement (men)"),
              (con, "norm_prevalence_male",
               "Men's norm prevalence vs connectivity", "Norm prevalence (men)")]
    fig, axes = plt.subplots(1, 4, figsize=(16.5, 4.4))
    for ax, (xc, yc, title, label) in zip(axes, panels):
        draw_panel(ax, df, xc, yc, title, label, colors, support_col)
    return finish_figure(fig, out_dir,
                         "figC07_mens_axis_connectivity.png", handles, n_cols_legend=11)


def figC08(df, out_dir, colors, handles, support_col):
    xcol = resolve_column(df, X_AXES["climate"])
    panels = [("gap_intensity", "Gap intensity (community)"),
              ("mean_gap_severity", "Mean gap severity (community)")]
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.6), sharex=True)
    for ax, (ycol, label) in zip(axes, panels):
        draw_panel(ax, df, xcol, ycol, f"{label} vs gender climate (quadrants)",
                   label, colors, support_col, quadrant=True)
    return finish_figure(fig, out_dir,
                         "figC08_climate_gap_quadrants.png", handles)


def figC09(df, out_dir, colors, handles, support_col):
    cli = resolve_column(df, X_AXES["climate"])
    con = resolve_column(df, X_AXES["connectivity"])
    if support_col is None:
        print("  warning: figC09 skipped (no support column found)")
        return None
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.6))
    draw_panel(axes[0], df, cli, support_col,
               "Fragment support vs gender climate", "Fragment support",
               colors, None, size_scale=False)
    draw_panel(axes[1], df, con, support_col,
               "Fragment support vs connectivity", "Fragment support",
               colors, None, size_scale=False)
    return finish_figure(fig, out_dir,
                         "figC09_support_diagnostics.png", handles)


def figC10(df, out_dir, colors, handles, support_col):
    panels = [("shrunk_restrictive_share_female", "shrunk_restrictive_share_male",
               "Restrictive share: women vs men"),
              ("norm_endorsement_female", "norm_endorsement_male",
               "Norm endorsement: women vs men"),
              ("shrunk_egalitarian_share_female", "shrunk_egalitarian_share_male",
               "Egalitarian share: women vs men")]
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.6))
    for ax, (yf, ym, title) in zip(axes, panels):
        draw_panel(ax, df, ym, yf, title + " (45-degree = agreement)",
                   "Women's index", colors, support_col, diag45=True)
        ax.set_xlabel("Men's index", fontsize=8)
    return finish_figure(fig, out_dir,
                         "figC10_female_male_agreement.png", handles)


def composition_panel(ax, df, gender, label):
    """Stacked aspiration-composition bars for one gender."""
    types_present = [t for t in ASP_TYPES if f"asp_{gender}_{t[0]}" in df.columns]
    ax.set_title(f"Aspiration composition by community ({label})", fontsize=9)
    if not types_present:
        ax.text(0.5, 0.5, f"column not found:\nasp_{gender}_asp_*",
                ha="center", va="center", transform=ax.transAxes,
                fontsize=9, color="#999999")
        ax.set_xticks([])
        ax.set_yticks([])
        print(f"  warning: composition panel ({gender}) skipped (missing asp_{gender}_asp_* columns)")
        return 0
    cols = [f"asp_{gender}_{k}" for k, _ in types_present]
    sub = df[["community_code", "country"] + cols].copy()
    sub["__total"] = sub[cols].sum(axis=1)
    sub = sub[sub["__total"] > 0].sort_values(["country", "community_code"]).reset_index(drop=True)
    n = len(sub)
    if n == 0:
        ax.text(0.5, 0.5, "no communities with aspiration composition data",
                ha="center", va="center", transform=ax.transAxes,
                fontsize=9, color="#999999")
        print(f"  warning: composition panel ({gender}) empty (no asp_{gender}_asp_* data)")
        return 0
    x = np.arange(n)
    bottom = np.zeros(n)
    cmap = plt.get_cmap("tab10")
    for j, (key, lab) in enumerate(types_present):
        c = f"asp_{gender}_{key}"
        vals = sub[c].fillna(0).to_numpy(dtype=float)
        ax.bar(x, vals, bottom=bottom, width=0.8, color=cmap(j),
               label=lab, edgecolor="none")
        bottom += vals
    ymax = max(1.0, float(np.nanmax(bottom))) * 1.14
    ax.set_ylim(0, ymax)
    ax.set_xlim(-0.6, n - 0.4)
    ax.set_xticks(x)
    ax.set_xticklabels(sub["community_code"], rotation=90, fontsize=6)
    countries = sub["country"].to_numpy()
    bounds = [0] + [i for i in range(1, n) if countries[i] != countries[i - 1]] + [n]
    for b0, b1 in zip(bounds[:-1], bounds[1:]):
        if b0 > 0:
            ax.axvline(b0 - 0.5, color="#bbbbbb", lw=0.8, zorder=1)
        ax.text((b0 + b1 - 1) / 2.0, max(1.0, float(np.nanmax(bottom))) * 1.02,
                countries[b0], ha="center", va="bottom", fontsize=7)
    ax.set_ylabel("Share of aspiration fragments", fontsize=8)
    ax.tick_params(axis="y", labelsize=7)
    ax.text(0.03, 0.95, f"n={n} communities with composition data",
            transform=ax.transAxes, fontsize=7, va="top", color="#333333")
    return n


def figC11(df, out_dir):
    fig, axes = plt.subplots(2, 1, figsize=(13.0, 8.0))
    composition_panel(axes[0], df, "female", "women")
    composition_panel(axes[1], df, "male", "men")
    cmap = plt.get_cmap("tab10")
    handles_t = [Patch(facecolor=cmap(j), label=lab)
                 for j, (_, lab) in enumerate(ASP_TYPES)]
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.legend(handles=handles_t, loc="lower center", ncol=6, fontsize=7,
               frameon=False,
               title="aspiration type (share of a community's aspiration fragments)",
               title_fontsize=7)
    path = out_dir / "figC11_aspiration_composition.png"
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


def metric_columns(df, min_coverage=0.4):
    """Auto-select community-level metric columns for pattern analysis."""
    n = len(df)
    cols = []
    for c in df.columns:
        if c in ("community_code", "country", "region"):
            continue
        if df[c].dtype.kind not in "fi":
            continue
        if c.startswith("n_") or c.startswith("support") \
                or c == "norm_consensus_n_questions":
            continue
        s = df[c].dropna()
        if len(s) < max(10, int(np.ceil(min_coverage * n))) or s.nunique() < 3:
            continue
        cols.append(c)
    return cols


def figC13(df, out_dir, colors, handles):
    """Pattern structure of the community-level metrics (v0.4.0: split
    into two figures, figC13a heatmap + figC13b PCA biplot). Returns a
    list of the two written paths."""
    cols = metric_columns(df)
    if len(cols) < 4:
        print("  warning: figC13 skipped (too few metric columns found)")
        return None
    print(f"  figC13: {len(cols)} metrics selected")
    corr = df[cols].corr(method="spearman")

    order = list(range(len(cols)))
    if HAS_HIER:
        D = 1.0 - corr.values
        np.fill_diagonal(D, 0.0)
        D = np.clip(D, 0.0, 2.0)
        try:
            Z = linkage(squareform(D, checks=False), method="average")
            order = list(leaves_list(Z))
        except Exception as exc:
            print(f"  warning: hierarchical ordering failed ({exc}); using input order")
    co = [cols[i] for i in order]
    C = corr.loc[co, co].values

    # figC13a: clustered Spearman correlation heatmap (own figure)
    figA = plt.figure(figsize=(11.0, 9.5))
    axA = figA.add_subplot(1, 1, 1)
    im = axA.imshow(C, cmap="RdBu_r", vmin=-1.0, vmax=1.0, aspect="equal")
    axA.set_xticks(range(len(co)))
    axA.set_xticklabels(co, rotation=90, fontsize=6)
    axA.set_yticks(range(len(co)))
    axA.set_yticklabels(co, fontsize=6)
    axA.set_title(f"Community-level metrics: clustered Spearman correlations (n={len(df)})",
                  fontsize=10)
    axA.tick_params(length=2)
    figA.colorbar(im, ax=axA, shrink=0.8, label="Spearman rho")
    pathA = out_dir / "figC13a_metric_patterns_correlations.png"
    figA.savefig(pathA, dpi=180, bbox_inches="tight")
    plt.close(figA)

    # figC13b: PCA biplot of the communities (own figure, country legend)
    X = df[co].copy()
    X = X.fillna(X.median())
    sd = X.std(ddof=0).replace(0.0, 1.0)
    Zm = (X - X.mean()) / sd
    U, S, Vt = np.linalg.svd(Zm.values, full_matrices=False)
    expl = (S ** 2) / np.sum(S ** 2)
    sc1, sc2 = U[:, 0] * S[0], U[:, 1] * S[1]
    figB = plt.figure(figsize=(11.0, 8.5))
    axB = figB.add_subplot(1, 1, 1)
    axB.axhline(0, color="#aaaaaa", lw=0.7, ls="--", zorder=1)
    axB.axvline(0, color="#aaaaaa", lw=0.7, ls="--", zorder=1)
    axB.scatter(sc1, sc2, s=55, c=[colors.get(c, "#7f7f7f") for c in df["country"]],
                edgecolor="#333333", lw=0.4, alpha=0.9, zorder=3)
    L = Vt[:2, :].T
    mag = np.sqrt(L[:, 0] ** 2 + L[:, 1] ** 2)
    top = np.argsort(mag)[::-1][:10]
    span = 0.8 * max(np.abs(sc1).max(), np.abs(sc2).max())
    for j in top:
        dx, dy = L[j, 0] / mag[top].max() * span, L[j, 1] / mag[top].max() * span
        axB.annotate("", xy=(dx, dy), xytext=(0, 0),
                     arrowprops=dict(arrowstyle="->", color="#333333", lw=0.9),
                     zorder=4)
        axB.text(dx * 1.06, dy * 1.06, co[j], fontsize=7, color="#333333",
                 ha="left" if dx >= 0 else "right",
                 va="bottom" if dy >= 0 else "top", zorder=5)
    axB.set_xlabel(f"PC1 ({expl[0] * 100:.0f}% of variance)", fontsize=9)
    axB.set_ylabel(f"PC2 ({expl[1] * 100:.0f}% of variance)", fontsize=9)
    axB.set_title("Communities on the first two principal components of the metric space",
                  fontsize=10)
    axB.tick_params(labelsize=8)
    axB.text(0.03, 0.95,
             f"n={len(df)} communities, {len(co)} metrics; median-imputed, z-scored",
             transform=axB.transAxes, fontsize=8, va="top", color="#333333")
    figB.tight_layout(rect=(0, 0.09, 1, 1))
    figB.legend(handles=handles, loc="lower center", ncol=11,
                fontsize=8, frameon=False, title="country (number of communities)",
                title_fontsize=8)
    pathB = out_dir / "figC13b_metric_patterns_pca.png"
    figB.savefig(pathB, dpi=180, bbox_inches="tight")
    plt.close(figB)
    return [pathA, pathB]


#! <%GTREE 3 main%>
def main():
    parser = argparse.ArgumentParser(
        description="Expert-discussion community-dots figure suite (GDR analysis layer)")
    parser.add_argument("--project-dir", required=True)
    args = parser.parse_args()
    project = Path(args.project_dir)
    out_dir = project / "Documentation" / "Results" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"project dir : {project}")
    print(f"figures dir : {out_dir}")

    df = build_analysis_frame(project)
    if "country" not in df.columns:
        raise ValueError("no country column in the analysis frame")
    support_col = resolve_column(df, SUPPORT_CANDIDATES)
    print(f"support column     : {support_col}")
    colors, handles = country_palette(df)
    print(f"countries          : {len(colors)}")

    builders = [
        ("figC01_women_norms_vs_climate.png",
         lambda: figC01_02(df, out_dir, colors, handles, support_col,
                           "female", "figC01_women_norms_vs_climate.png")),
        ("figC02_men_norms_vs_climate.png",
         lambda: figC01_02(df, out_dir, colors, handles, support_col,
                           "male", "figC02_men_norms_vs_climate.png")),
        ("figC03_gender_differences_vs_climate.png",
         lambda: figC03(df, out_dir, colors, handles, support_col)),
        ("figC04_gap_outcomes_vs_climate.png",
         lambda: figC04(df, out_dir, colors, handles, support_col)),
        ("figC05_aspirations_vs_climate.png",
         lambda: figC05(df, out_dir, colors, handles, support_col)),
        ("figC06_validation_pair.png",
         lambda: figC06(df, out_dir, colors, handles, support_col)),
        ("figC07_mens_axis_connectivity.png",
         lambda: figC07(df, out_dir, colors, handles, support_col)),
        ("figC08_climate_gap_quadrants.png",
         lambda: figC08(df, out_dir, colors, handles, support_col)),
        ("figC09_support_diagnostics.png",
         lambda: figC09(df, out_dir, colors, handles, support_col)),
        ("figC10_female_male_agreement.png",
         lambda: figC10(df, out_dir, colors, handles, support_col)),
        ("figC11_aspiration_composition.png",
         lambda: figC11(df, out_dir)),
        ("figC13a+figC13b_metric_patterns.png",
         lambda: figC13(df, out_dir, colors, handles)),
    ]

    written, failed = [], []
    for name, build in builders:
        try:
            path = build()
            if path is not None:
                written.extend(path if isinstance(path, (list, tuple)) else [path])
        except Exception:
            failed.append(name)
            print(f"  ERROR in {name}:")
            traceback.print_exc()

    print("\nwritten:")
    for p in written:
        print(f"  {p.name}")
    if failed:
        print("\nFAILED (see errors above):")
        for name in failed:
            print(f"  {name}")
    print("\ndone.")


if __name__ == "__main__":
    main()
#============================   End Of File   ================================
