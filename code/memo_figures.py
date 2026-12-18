#<%REGION File header%>
#=============================================================================
# File      : memo_figures.py
# Author    : Gideon Kruseman (info@gkruseman.nl)
# Version   : 1.3.2
# Date      : 2026-12-06
# Change log:
#        Date     : 2026-12-06
#        Version  : 1.3.2
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Fig 09 fragment-level strip annotation neutralized
#                    (review round B, finding M8): the editorial note
#                    drawn inside the plot area ('  <- the study's only
#                    significant mediation-style result') is replaced by
#                    the neutral '(both paths p < 0.05)'. No statistics,
#                    layout or other figure content changed.
#        Date     : 2026-12-02
#        Version  : 1.3.1
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Embedded figure numbers removed from the rendered
#                    titles (user request: the memo numbers its own
#                    figures, so the in-image "Fig. NN." prefix is
#                    redundant and can collide with the memo numbering).
#                    fig 08 and fig 09 suptitles now start directly
#                    with the descriptive text; the other memo figures
#                    never carried embedded numbers.
#        Date     : 2026-12-02
#        Version  : 1.3.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Fig 09 redesign (user report: the mediation path
#                    diagram was not readable). The v1.2.0 figure drew
#                    a single pooled three-box diagram (climate ->
#                    norm endorsement -> aspiration share) estimated
#                    in-script, which was too cramped to read and did
#                    not match the memo's H6 mediation analysis. Fig 09
#                    now renders the pipeline mediation results
#                    (outputs/mediation/mediation_results.json, new
#                    config key paths.mediation_results with the
#                    standard outputs location as fallback): one
#                    readable panel per community-level arm (z1
#                    beyond-traditional aspirations and z2 mean gap
#                    severity, per gender) with significance-coded
#                    a/b/c' paths, total c and indirect a*b with the
#                    percentile bootstrap CI, plus the fragment-level
#                    arm as a bottom strip; the in-script statsmodels
#                    estimation is removed (no parallel model).
#        Date     : 2026-11-30
#        Version  : 1.2.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Expert-methods adoption (analysis plan v2.0.4,
#                    amendment e, from the domain experts' methods
#                    document methods_of_analysis_nov26_SH.md): (1) fig
#                    06 correlation heatmap now runs on the ANALYSIS table
#                    (memo indices + official Lopez & Frelat scores) and
#                    adds the official gender climate / opportunity /
#                    connectivity rows plus the four build_memo_indices
#                    v1.4.0 constructs (norm prevalence, norm rigidity,
#                    gap prevalence, gap intensity) to the pooled panel,
#                    and their per-gender columns plus the official
#                    climate to the gender panels - the experts'
#                    suggested correlation heatmap (x vs indices, the
#                    cross-country comparison view); columns absent from
#                    older memo tables are skipped by presence, so the
#                    figure stays backward compatible; (2) the
#                    official-scores validation crosscheck extends to
#                    the new indices, per gender and as gender
#                    differences; (3) fig 10 gender comparison adds the
#                    four new constructs to gender_comparison_indices
#                    (config).
#        Date     : 2026-11-30
#        Version  : 1.1.1
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Real-run fix: fig 10 crashed with KeyError 'country'
#                    because lopez_official_scores.csv also carries a
#                    country (and region) column; merging the official
#                    scores as-is silently renamed the analysis table's
#                    own country column to country_x/country_y. Harmless
#                    for figs 08-09 (they only use the score columns),
#                    fatal for fig 10, which colors the analysis table
#                    by country. The official scores' overlapping
#                    columns are now dropped before the merge (logged),
#                    and fig 10 falls back to a single color when the
#                    analysis table has no country column at all.
#        Date     : 2026-11-30
#        Version  : 1.1.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Gender-difference views (user request "differences by
#                    gender"): (1) new fig 10 gender_comparison - female vs
#                    male paired scatter per memo index with the 45-degree
#                    line (distance from the line = the gender difference)
#                    and the cross-gender Spearman agreement; (2) gender
#                    panels inside the existing figures: fig 02 (stance
#                    shares pooled/female/male), fig 06 (correlation
#                    heatmap per gender), fig 07 (endorsement vs wide-gap
#                    share per gender, each panel with its own
#                    constant-input guard); (3) the official-scores
#                    validation crosscheck now also correlates the official
#                    Lopez & Frelat axes with the per-gender indices and
#                    the female-minus-male gender-difference columns;
#                    (4) the norm-endorsement score is read from the
#                    build_memo_indices v1.3.0 memo table when present
#                    (pooled + per gender + difference); the in-script
#                    computation (now also per gender) stays as a
#                    backward-compatible fallback for old memo tables.
#        Date     : 2026-11-30
#        Version  : 1.0.2
#        Author   : Gideon Kruseman / Vibe
#        Changes  : From the first real-data run: (1) fig 07 now guards
#                    constant inputs before computing the Spearman
#                    correlation (previously scipy ConstantInputWarning and
#                    "rho = nan" in the annotation when the memo wide-gap
#                    share was constant; root cause of the constant input
#                    itself was the build_memo_indices v1.2.0 gap-label
#                    matching fix); when either axis is constant the
#                    annotation reads n/a and a warning is logged.
#                    (2) The official-climate-vs-norm-endorsement sign-flip
#                    warning now fires only when the correlation is STRONGLY
#                    negative (spearman rho < -0.3): a weak negative is the
#                    theoretically expected direction (higher official
#                    climate = more egalitarian; higher endorsement = more
#                    traditional confirmed), and the observed rho = -0.028
#                    (p = 0.84) is noise, not a sign flip.
#        Date     : 2026-11-30
#        Version  : 1.0.1
#        Author   : Gideon Kruseman / Vibe
#        Changes  : correlate() helper guards constant vectors and n < 3
#                    complete pairs (Spearman undefined; the validation
#                    table writes None instead of failing).
#        Date     : 2026-11-30
#        Version  : 1.0.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Merged generate_memo_figures_all.py (v2.0.0) and
#                    lopez_official_crosscheck.py (v1.0.0) into the standard
#                    pipeline: --project-dir, two-level JSON configs, loader
#                    contract, logbook. Fixes applied in the merge:
#                    (1) co-occurrence lift now uses per-indicator fragment
#                    counts via groupby/nunique (drop_duplicates undercounted
#                    multi-tagged fragments and inflated lift);
#                    (2) all sample sizes and fragment counts in titles are
#                    computed from the data, never hard-coded;
#                    (3) norm-endorsement trend line replaced by a robust
#                    Theil-Sen fit (the old rank-interpolation broke on ties);
#                    (4) endorsement coding uses nuancing = +0.5, aligned
#                    with the master-table nuancing_weight setting;
#                    (5) mediation path diagram title no longer claims
#                    bootstrap CIs (coefficients are OLS point estimates);
#                    (6) explicit warning when reproduced-vs-official PC
#                    correlation is negative (possible sign flip);
#                    (7) groupby().apply() replaced by named aggregations
#                    (pandas >= 2.2 FutureWarning).
r"""
Generates the "Light touch ML approaches" memo figure set as external PNG
files, driven entirely by the two-level project configuration (generic
config + specific config). Figures whose input data are not present in the
project input_data directory are skipped with a warning, so the script can
run on any subset of the available inputs. From v1.1.0 the set includes the
gender-difference views: gender panels in figures 02, 06 and 07 and the new
figure 10 (female vs male paired comparison per memo index).
"""
#        Remarks   :
r"""
Run as:
    python scripts\memo_figures.py --project-dir C:\QDP_projects\GDR_Analysis_20261129
Optional inputs (place in the project input_data directory, referenced in
config/specific_config/memo_figures_specific.json):
    - community_master_table.csv : memo index table (pooled AND per-gender
      shrunk shares, gap shares, endorsement; norm consensus, norm flux)
      -> figures 02-04, 06-07, 10 (gender panels need the build_memo_indices
      v1.3.0 per-gender columns)
    - lopez_official_scores.csv  : official Lopez & Frelat (2022) PC scores
      (community_code, gender_climate, opportunity, connectivity)
    - lopez_community_pcs.csv    : provisional FAMD reproduction of the PCs
      (community_code, lopez_gender_climate, lopez_opportunity,
      lopez_connectivity)
Figures 02-10 regenerate from the memo; endorsement scores come from the
memo table when present, computed in-script from the flat inference results
otherwise (backward-compatible fallback).
"""

#! <%GTREE 0 Documentation%>
#! <%GTREE 0.1 purpose%>
# Generate all memo figures (community indices, norm consensus, norm flux,
# indicator co-occurrence network, correlation heatmap, endorsement vs gap,
# official Lopez & Frelat validation, mediation path diagram, female-vs-male
# gender comparison) as external PNG files from project-configured inputs,
# plus the official-scores validation correlation table (now also per gender
# and for the gender-difference columns).

#! <%GTREE 0.2 requirements%>
# Python 3.10+; pandas, numpy, scipy, matplotlib, networkx, statsmodels.

#! <%GTREE 0.3 datainput%>
#! <%GTREE 0.3.1 Configuration Files%>
# config/memo_figures_config.json ->
# config/specific_config/memo_figures_specific.json

#! <%GTREE 0.3.2 Data files%>
# input_data/<variant>_flat_inference_results.csv (network, endorsement fallback)
# input_data/community_master_table.csv (memo indices incl. per-gender; optional)
# input_data/lopez_official_scores.csv (optional)
# input_data/lopez_community_pcs.csv (optional)
# outputs/mediation/mediation_results.json (fig 09; run mediation.py first)

#! <%GTREE 0.4 output%>
# outputs/memo_figures/fig{number}_{name}.png (one per configured figure)
# outputs/memo_figures/memo_figures_index.json : figure -> file map + skipped
# outputs/memo_figures/official_validation_correlations.csv (crosscheck,
#     pooled + per-gender indices + gender-difference columns)

#! <%GTREE 0.5 code structure%>
# 1 initialization -> 2 figure functions + endorsement/crosscheck helpers ->
# 3 main: load inputs, resolve endorsement columns, run config-driven figure
# loop
#=============================================================================
#<%/REGION File header%>
#! <%GTREE 1 initialization%>
#! <%GTREE 1.1 import libraries%>
import argparse
import json
import logging
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from scipy import stats

# <%GTREE 1.2 Setup Python path%>
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

# <%GTREE 1.3 import local components%>
try:
    from src.data_engineering.project_config import load_project_configs
    from src.data_engineering.logbook import log_run_completion
    _HAS_SRC = True
except ImportError:
    _HAS_SRC = False

# <%GTREE 1.4 set-up logging%>
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

# <%GTREE 1.5 load configuration%>
DEFAULTS = {
    "run_time_config": {
        "coverage_variant": "conservative",
        "dpi": 160, "default_fig_width": 9.0, "default_fig_height": 4.5,
        "exclude_communities": ["IN10"],
        "country_colors": {"Bangladesh": "#1f77b4", "India": "#e07b39",
                           "Pakistan": "#2ca02c", "Ethiopia": "#d62728",
                           "Nepal": "#9467bd", "Uzbekistan": "#17becf"},
        "endorsement_weights": {"confirming": 1.0, "nuancing": 0.5, "opposing": -1.0},
        "endorsement_indicator_prefix": "Perceptions of gender norms",
        "endorsement_exclude_indicator_suffix": "gender equality",
        "gender_column": "gender",
        "gender_values": ["female", "male"],
        "correlation_method": "spearman",
        "sign_flip_warning_threshold": -0.3,
        "gender_comparison_indices": [
            {"label": "Egalitarian share", "column": "shrunk_egalitarian_share"},
            {"label": "Restrictiveness share", "column": "shrunk_restrictive_share"},
            {"label": "Aspiration share", "column": "shrunk_aspiration_share"},
            {"label": "Wide-gap share", "column": "wide_gap_share"},
            {"label": "Mean gap severity", "column": "mean_gap_severity"},
            {"label": "Norm endorsement", "column": "norm_endorsement"},
            {"label": "Norm prevalence", "column": "norm_prevalence"},
            {"label": "Norm rigidity", "column": "norm_rigidity"},
            {"label": "Gap prevalence", "column": "gap_prevalence"},
            {"label": "Gap intensity", "column": "gap_intensity"}
        ],
        "figures": [
            {"number": "02", "name": "community_indices", "function": "community_indices"},
            {"number": "03", "name": "norm_consensus_by_community", "function": "norm_consensus"},
            {"number": "04", "name": "norm_flux_by_community", "function": "norm_flux"},
            {"number": "05", "name": "indicator_cooccurrence_network", "function": "cooccurrence_network"},
            {"number": "06", "name": "community_correlation_heatmap", "function": "correlation_heatmap"},
            {"number": "07", "name": "norm_endorsement_vs_gap", "function": "norm_endorsement_vs_gap"},
            {"number": "08", "name": "lopez_official_validation", "function": "lopez_official_validation"},
            {"number": "09", "name": "mediation_path_diagram", "function": "mediation_path_diagram"},
            {"number": "10", "name": "gender_comparison", "function": "gender_comparison"}
        ]
    }
}


def load_and_validate_configs():
    """Load and validate all configuration files for script."""
    logger.info("Loading and validating configurations...")
    parser = argparse.ArgumentParser(description="Memo figure set (config-driven)")
    parser.add_argument("--project-dir", required=True)
    args = parser.parse_args()
    if _HAS_SRC:
        return load_project_configs(args.project_dir, "memo_figures",
                                    defaults={(("run_time_config", k)): v for k, v in DEFAULTS["run_time_config"].items()})
    raise RuntimeError("src.data_engineering.project_config not available")

#! <%GTREE 1.6 manage warnings%>
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

#! <%GTREE 2 functions%>

# <%GTREE 2.0 output helpers%>
def figure_path(outdir, spec):
    """Output path for a figure spec: fig{number}_{name}.png."""
    return outdir / f"fig{spec['number']}_{spec['name']}.png"


def save_figure(fig, outdir, spec, dpi):
    """Save a figure to its configured path."""
    out = figure_path(outdir, spec)
    fig.savefig(out, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    return out


def _gendered(df, col, gender):
    """Column name for a per-gender index, or None when absent/all-NaN."""
    c = f"{col}_{gender}"
    if c in df.columns and df[c].notna().any():
        return c
    return None

# <%GTREE 2.1 fig 02: community indices scatter (pooled + gender panels)%>
def _indices_panel(ax, d, xcol, ycol, title, rc):
    """One stance-share scatter panel (pooled or one gender)."""
    for country, g in d.groupby("country"):
        ax.scatter(g[xcol], g[ycol], s=45, alpha=0.85, edgecolors="white",
                   color=rc["country_colors"].get(country, "gray"), label=country)
    for _, r in d.iterrows():
        ax.annotate(r["community_code"], (r[xcol], r[ycol]),
                    xytext=(4, 3), textcoords="offset points", fontsize=6.5,
                    color="#555555")
    if d[xcol].nunique() >= 2 and d[ycol].nunique() >= 2:
        rho = stats.spearmanr(d[xcol], d[ycol])[0]
        rho_txt = f"{rho:.2f}"
    else:
        rho_txt = "n/a"
    ax.text(0.02, 0.97, f"rho = {rho_txt}   (n = {len(d)})",
            transform=ax.transAxes, va="top", fontsize=9, fontweight="bold",
            bbox=dict(facecolor="white", edgecolor="#cccccc", alpha=0.9))
    ax.set_xlabel("Restrictiveness share (soft count, shrunk)")
    ax.set_ylabel("Egalitarian share (soft count, shrunk)")
    ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.25, ls=":")


def fig_community_indices(df, spec, outdir, rc):
    """Egalitarian vs restrictiveness soft shares by community (n computed).
    v1.1.0: pooled panel plus one panel per gender when the memo table
    carries the per-gender stance shares (build_memo_indices v1.3.0)."""
    panels = [("all", "Pooled", "shrunk_restrictive_share",
               "shrunk_egalitarian_share")]
    for g, gtitle in (("female", "Women's fragments"),
                      ("male", "Men's fragments")):
        xc = _gendered(df, "shrunk_restrictive_share", g)
        yc = _gendered(df, "shrunk_egalitarian_share", g)
        if xc and yc:
            panels.append((g, gtitle, xc, yc))
    n = len(panels)
    fig, axes = plt.subplots(1, n, figsize=(6.2 * n, 5.5), squeeze=False)
    first = True
    for ax, (g, gtitle, xc, yc) in zip(axes[0], panels):
        _indices_panel(ax, df.dropna(subset=[xc, yc]), xc, yc, gtitle, rc)
        if first and n > 1:
            ax.legend(loc="lower right", fontsize=7, framealpha=0.9)
            first = False
    fig.suptitle("Probability-weighted community indices with Bayesian "
                 "shrinkage, pooled and by respondent gender",
                 fontsize=11, y=1.01)
    fig.tight_layout()
    return save_figure(fig, outdir, spec, rc["dpi"])

# <%GTREE 2.2 fig 03: norm consensus ranking%>
def fig_norm_consensus(df, spec, outdir, rc):
    """Consensus score ranking by community (n computed)."""
    d = df.dropna(subset=["norm_consensus"]).sort_values("norm_consensus")
    fig, ax = plt.subplots(figsize=(7.5, 6))
    colors = [rc["country_colors"].get(c, "gray") for c in d["country"]]
    ax.barh(d["community_code"], d["norm_consensus"], color=colors, alpha=0.9,
            edgecolor="white")
    ax.set_xlabel("Norm-consensus score (mean pairwise TF-IDF cosine)")
    ax.set_title(f"Norm consensus by community (n = {len(d)}): "
                 "low = contested norms, high = consensus")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in rc["country_colors"].values()]
    ax.legend(handles, rc["country_colors"].keys(), fontsize=8, loc="lower right")
    ax.grid(axis="x", alpha=0.25, ls=":")
    fig.tight_layout()
    return save_figure(fig, outdir, spec, rc["dpi"])

# <%GTREE 2.3 fig 04: norm flux ranking%>
def fig_norm_flux(df, spec, outdir, rc):
    """Norm-flux ranking by community (n computed)."""
    d = df.dropna(subset=["norm_flux"]).sort_values("norm_flux")
    fig, ax = plt.subplots(figsize=(7.5, 6))
    colors = [rc["country_colors"].get(c, "gray") for c in d["country"]]
    ax.barh(d["community_code"], d["norm_flux"], color=colors, alpha=0.9,
            edgecolor="white")
    ax.set_xlabel("Norm-flux score (1 - descriptive/injunctive similarity)")
    ax.set_title(f"Norm flux by community (n = {len(d)}): "
                 "higher = described and prescribed worlds diverge")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in rc["country_colors"].values()]
    ax.legend(handles, rc["country_colors"].keys(), fontsize=8, loc="lower right")
    ax.grid(axis="x", alpha=0.25, ls=":")
    fig.tight_layout()
    return save_figure(fig, outdir, spec, rc["dpi"])

# <%GTREE 2.4 fig 05: indicator co-occurrence network%>
def fig_cooccurrence_network(flat, spec, outdir, rc):
    """Indicator co-occurrence network with lift edges.

    v1.0.0 fix: per-indicator fragment counts use groupby/nunique over ALL
    tagged fragments; the earlier drop_duplicates('text_fragment') kept only
    the first indicator per multi-tagged fragment, undercounting indicators
    and inflating lift."""
    frag = flat.groupby("text_fragment")["predicted_indicator"].apply(set)
    multi = frag[frag.apply(len) > 1]
    ind_counts = flat.groupby("predicted_indicator")["text_fragment"].nunique()
    n_frag = len(frag)
    G = nx.Graph()
    pair_counts = {}
    for s in multi:
        s = sorted(s)
        for a in range(len(s)):
            for b in range(a + 1, len(s)):
                pair_counts[(s[a], s[b])] = pair_counts.get((s[a], s[b]), 0) + 1
    for (a, b), c in pair_counts.items():
        lift = (c * n_frag) / (ind_counts.get(a, 1) * ind_counts.get(b, 1))
        G.add_edge(a, b, weight=c, lift=lift)
    labels = {n: n.replace(
        "Perceptions of gender norms by young women and men:", "").strip()
        for n in G.nodes}
    pos = nx.spring_layout(G, k=0.9, seed=42)
    fig, ax = plt.subplots(figsize=(10, 7.5))
    deg = nx.degree_centrality(G)
    node_sizes = [1200 * deg[n] + 150 for n in G.nodes]
    nx.draw_networkx_nodes(G, pos, ax=ax, node_size=node_sizes,
                           node_color="#4a7fb5", alpha=0.85, edgecolors="white")
    weights = [G[u][v]["weight"] for u, v in G.edges]
    nx.draw_networkx_edges(G, pos, ax=ax, width=[0.6 * w for w in weights],
                           alpha=0.5, edge_color="#888888")
    nx.draw_networkx_labels(G, pos, labels=labels, ax=ax, font_size=7.5)
    ax.set_title(f"Indicator co-occurrence network ({len(multi)} multi-tagged "
                 "fragments; node size = degree centrality)")
    ax.axis("off")
    fig.tight_layout()
    return save_figure(fig, outdir, spec, rc["dpi"])

# <%GTREE 2.5 fig 06: community-level correlation heatmap (pooled + gender)%>
def _heatmap(ax, d, cols, title):
    """One Spearman correlation heatmap panel."""
    renamed = d[list(cols)].rename(columns=cols)
    corr = renamed.corr(method="spearman", numeric_only=True)
    ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=35, ha="right",
                  fontsize=7.5)
    ax.set_yticks(range(len(corr)), corr.columns, fontsize=7.5)
    for i in range(len(corr)):
        for j in range(len(corr)):
            v = corr.iloc[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7,
                    color="white" if abs(v) > 0.55 else "#222222")
    ax.set_title(title, fontsize=10)


def fig_correlation_heatmap(df, spec, outdir, rc):
    """Spearman correlation heatmap of indices and gap outcomes (n computed).
    v1.1.0: pooled panel plus one heatmap per gender (pooled consensus/flux
    kept, labeled, because they are computed on all fragments). v1.2.0:
    runs on the analysis table (memo + official scores) and adds the
    official Lopez & Frelat axes plus the build_memo_indices v1.4.0
    constructs (norm prevalence/rigidity, gap prevalence/intensity) to
    the pooled panel, and their per-gender columns plus the official
    climate to the gender panels; absent columns are skipped by presence
    (backward compatible with older memo tables)."""
    official_cols = {
        "off_gender_climate": "Official gender climate",
        "off_opportunity": "Official opportunity",
        "off_connectivity": "Official connectivity",
    }
    new_cols = {
        "norm_prevalence": "Norm prevalence",
        "norm_rigidity": "Norm rigidity",
        "gap_prevalence": "Gap prevalence",
        "gap_intensity": "Gap intensity",
    }
    pooled_cols = {
        "norm_flux": "Norm flux",
        "norm_consensus": "Norm consensus",
        "shrunk_egalitarian_share": "Egalitarian share",
        "shrunk_restrictive_share": "Restrictiveness share",
        "shrunk_aspiration_share": "Aspiration share",
        "wide_gap_share": "Wide-gap share",
        "mean_gap_severity": "Mean gap severity",
    }
    pooled_cols.update(new_cols)
    pooled_cols.update(official_cols)
    gendered_cols = {
        "shrunk_egalitarian_share": "Egalitarian share",
        "shrunk_restrictive_share": "Restrictiveness share",
        "shrunk_aspiration_share": "Aspiration share",
        "wide_gap_share": "Wide-gap share",
        "mean_gap_severity": "Mean gap severity",
    }
    panels = [("all", "Pooled", pooled_cols)]
    for g, gtitle in (("female", "Women's fragments"),
                      ("male", "Men's fragments")):
        cols = {"norm_flux": "Norm flux (pooled)",
                "norm_consensus": "Norm consensus (pooled)"}
        cols.update({f"{k}_{g}": v for k, v in gendered_cols.items()})
        if all(_gendered(df, k, g) for k in gendered_cols):
            # v1.2.0: per-gender new constructs (presence-filtered) and the
            # community-level official climate row in both gender panels
            cols.update({f"{k}_{g}": v for k, v in new_cols.items()
                         if _gendered(df, k, g)})
            if "off_gender_climate" in df.columns:
                cols["off_gender_climate"] = "Official gender climate"
            panels.append((g, gtitle, cols))
    n = len(panels)
    fig, axes = plt.subplots(1, n, figsize=(6.0 * n, 6.0), squeeze=False)
    for ax, (g, gtitle, cols) in zip(axes[0], panels):
        present = {c: lab for c, lab in cols.items() if c in df.columns}
        _heatmap(ax, df, present, f"{gtitle} (n = {len(df.dropna(subset=list(present)))})")
    fig.suptitle("Community-level correlation matrix (indices and official "
                 "scores), pooled and by respondent gender", fontsize=11, y=1.01)
    fig.tight_layout()
    return save_figure(fig, outdir, spec, rc["dpi"])

# <%GTREE 2.6 endorsement scores (fallback, pooled + per gender)%>
def endorsement_scores(flat, rc):
    """Direction-aware norm endorsement per community, pooled and per
    respondent gender. v1.1.0: this is the FALLBACK used only when the memo
    table (build_memo_indices v1.3.0+) does not already carry the
    norm_endorsement columns; the coding is identical.

    Weighted mean of endorsement scores (confirming=+1, nuancing=+0.5,
    opposing=-1 by default, configurable) over norm-tagged fragments,
    excluding the dichotomous gender-equality indicator. Weights are
    classification probabilities."""
    norm = flat[flat["predicted_indicator"].str.startswith(
        rc["endorsement_indicator_prefix"])].copy()
    excl = rc["endorsement_exclude_indicator_suffix"]
    if excl:
        norm = norm[~norm["predicted_indicator"].str.endswith(excl)]
    wmap = rc["endorsement_weights"]

    def direction_of(classification):
        for prefix, score in wmap.items():
            if str(classification).lower().startswith(prefix):
                return float(score)
        return np.nan

    norm = norm.assign(
        direction=norm["predicted_classification"].apply(direction_of),
        w=norm["classification_probability"])
    unmatched = int(norm["direction"].isna().sum())
    norm = norm.dropna(subset=["direction"])
    if unmatched:
        logger.warning("%d norm fragments had no matching classification prefix "
                       "(endorsement_weights keys: %s)", unmatched, list(wmap))
    norm = norm.assign(_dw=norm["direction"] * norm["w"])
    pooled = norm.groupby("community_code").agg(
        _dw=("_dw", "sum"), _w=("w", "sum")).reset_index()
    pooled["norm_endorsement"] = pooled["_dw"] / pooled["_w"]
    out = pooled[["community_code", "norm_endorsement"]].copy()
    gcol = rc.get("gender_column", "gender")
    gvals = rc.get("gender_values", ["female", "male"])
    if gcol in norm.columns:
        g = norm[gcol].astype(str).str.strip().str.lower()
        norm = norm.assign(_gender=g.where(g.isin(gvals), "unknown"))
        for gv in gvals:
            sub = norm[norm["_gender"] == gv]
            gagg = sub.groupby("community_code").agg(
                _dw=("_dw", "sum"), _w=("w", "sum")).reset_index()
            gagg[f"norm_endorsement_{gv}"] = gagg["_dw"] / gagg["_w"]
            out = out.merge(gagg[["community_code", f"norm_endorsement_{gv}"]],
                            on="community_code", how="left")
        if "norm_endorsement_female" in out.columns and \
                "norm_endorsement_male" in out.columns:
            out["norm_endorsement_gender_difference"] = (
                out["norm_endorsement_female"] - out["norm_endorsement_male"])
    return out

# <%GTREE 2.7 fig 07: endorsement vs gap with Theil-Sen trend (gender panels)%>
def _endo_gap_panel(ax, d, xcol, ycol, title, rc):
    """One endorsement-vs-gap scatter panel with Theil-Sen trend and the
    constant-input guard (v1.0.2, applied per panel in v1.1.0)."""
    for country, g in d.groupby("country"):
        ax.scatter(g[xcol], g[ycol], s=45, alpha=0.85, edgecolors="white",
                   color=rc["country_colors"].get(country, "gray"), label=country)
    for _, r in d.iterrows():
        ax.annotate(r["community_code"], (r[xcol], r[ycol]),
                    xytext=(4, 3), textcoords="offset points", fontsize=6.5,
                    color="#555555")
    if d[xcol].nunique() < 2 or d[ycol].nunique() < 2:
        logger.warning("fig 07 (%s): constant input (endorsement %d distinct, "
                       "wide-gap share %d distinct values over %d communities); "
                       "Spearman undefined, annotation reads n/a",
                       title, d[xcol].nunique(), d[ycol].nunique(), len(d))
        rho, p = float("nan"), float("nan")
    else:
        rho, p = stats.spearmanr(d[xcol], d[ycol])
    if len(d) >= 3 and d[ycol].nunique() >= 2:
        slope, intercept, _, _ = stats.theilslopes(d[ycol], d[xcol])
        xs = np.linspace(d[xcol].min(), d[xcol].max(), 50)
        ax.plot(xs, intercept + slope * xs, color="#333333", lw=1.4, ls="--",
                alpha=0.7, label="Theil-Sen trend")
    rho_txt = "n/a" if np.isnan(rho) else f"{rho:.2f}"
    p_txt = "n/a" if np.isnan(p) else f"{p:.3f}"
    ax.text(0.02, 0.97, f"rho = {rho_txt}   (n = {len(d)}, p = {p_txt})",
            transform=ax.transAxes, va="top", fontsize=9, fontweight="bold",
            bbox=dict(facecolor="white", edgecolor="#cccccc", alpha=0.9))
    ax.set_xlabel("Norm endorsement (+1 = traditional, -1 = opposed)")
    ax.set_ylabel("Wide-gap share")
    ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.25, ls=":")
    ax.legend(loc="lower right", fontsize=7, framealpha=0.9)


def fig_norm_endorsement_vs_gap(endo, memo_master, spec, outdir, rc):
    """Direction-aware norm endorsement vs wide-gap share, pooled and per
    respondent gender (v1.1.0 gender panels; v1.0.0 Theil-Sen fix; v1.0.2
    constant-input guard per panel)."""
    master = memo_master[~memo_master["community_code"].isin(rc["exclude_communities"])]
    merged = master.merge(endo, on="community_code", how="left",
                          suffixes=("", "_endo"))
    panels = [("Pooled", "norm_endorsement", "wide_gap_share")]
    for g, gtitle in (("female", "Women's fragments"),
                      ("male", "Men's fragments")):
        xc = f"norm_endorsement_{g}"
        yc = f"wide_gap_share_{g}"
        if xc in merged.columns and yc in merged.columns and \
                merged[xc].notna().any() and merged[yc].notna().any():
            panels.append((gtitle, xc, yc))
    n = len(panels)
    fig, axes = plt.subplots(1, n, figsize=(6.2 * n, 5.2), squeeze=False)
    for ax, (title, xc, yc) in zip(axes[0], panels):
        d = merged.dropna(subset=[xc, yc])
        if len(d):
            _endo_gap_panel(ax, d, xc, yc, title, rc)
    fig.suptitle("Direction-aware norm endorsement vs aspiration-attainment "
                 "gap, pooled and by respondent gender", fontsize=11, y=1.01)
    fig.tight_layout()
    return save_figure(fig, outdir, spec, rc["dpi"])

# <%GTREE 2.8 fig 08: official Lopez & Frelat validation%>
def fig_lopez_official_validation(analysis, cmp_df, spec, outdir, rc):
    """A: reproduced vs official climate PC (cross-check).
    B: official climate vs norm endorsement. v1.0.0: explicit warning when
    the reproduced-vs-official correlation is negative (possible PC sign
    flip; PC signs are arbitrary)."""
    fig, axes = plt.subplots(1, 2, figsize=(rc["default_fig_width"],
                                            rc["default_fig_height"]))
    ax = axes[0]
    r, _ = stats.pearsonr(cmp_df["lopez_gender_climate"],
                          cmp_df["off_gender_climate"])
    if r < 0:
        logger.warning("Reproduced vs official gender-climate PC correlation is "
                       "NEGATIVE (r = %.3f): possible PC sign flip - check the "
                       "a-priori sign alignment before using these scores", r)
    ax.scatter(cmp_df["lopez_gender_climate"], cmp_df["off_gender_climate"],
               s=28, color="#4477aa", alpha=0.75, edgecolor="none")
    lim = [min(cmp_df["lopez_gender_climate"].min(),
               cmp_df["off_gender_climate"].min()) - 0.5,
           max(cmp_df["lopez_gender_climate"].max(),
               cmp_df["off_gender_climate"].max()) + 0.5]
    ax.plot(lim, lim, ls="--", color="grey", lw=0.8)
    ax.set_xlim(lim); ax.set_ylim(lim)
    ax.set_xlabel("Reproduced gender climate PC1 (FAMD, provisional)")
    ax.set_ylabel("Official gender climate PC1 (Lopez et al. 2022)")
    ax.set_title(f"A. Reproduction cross-check (n={len(cmp_df)})\n"
                 f"Pearson r = {r:.2f}", fontsize=10)
    ax = axes[1]
    ok = analysis["off_gender_climate"].notna() & analysis["norm_endorsement"].notna()
    d = analysis[ok]
    rho, p = stats.spearmanr(d["off_gender_climate"], d["norm_endorsement"])
    ax.scatter(d["off_gender_climate"], d["norm_endorsement"], s=45,
               color="#cc6677", alpha=0.85, edgecolor="none")
    for _, row in d.iterrows():
        ax.annotate(row["community_code"],
                    (row["off_gender_climate"], row["norm_endorsement"]),
                    fontsize=6, xytext=(3, 3), textcoords="offset points")
    z = np.polyfit(d["off_gender_climate"], d["norm_endorsement"], 1)
    xs = np.linspace(d["off_gender_climate"].min(),
                     d["off_gender_climate"].max(), 50)
    ax.plot(xs, z[0] * xs + z[1], color="#cc6677", lw=1.2, ls="--")
    ax.set_xlabel("Official gender climate PC1 (higher = more egalitarian)")
    ax.set_ylabel("Norm endorsement (higher = more traditional)")
    ax.set_title(f"B. Convergent validation (n={len(d)})\n"
                 f"Spearman rho = {rho:.2f} (p = {p:.3f})", fontsize=10)
    fig.suptitle(f"Official Lopez & Frelat gender climate: "
                 "reproduction cross-check and convergent validation",
                 fontsize=11, y=1.02)
    fig.tight_layout()
    return save_figure(fig, outdir, spec, rc["dpi"])

# <%GTREE 2.9 fig 09: mediation path diagram (pipeline mediation results)%>
def _mediation_panel(ax, arm, glabel, zlabel, ztitle):
    """Draw one community-level mediation arm as a three-box path diagram:
    official gender climate -> perceived restrictive norms (mediator) ->
    outcome, with the a-path, b-path, direct c' and total c read from the
    pipeline arm dict (mediation.py output). Significant paths (p < 0.05)
    are drawn dark green and bold; null paths are gray. v1.3.0."""
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.set_title(f"{glabel}: {ztitle}", fontsize=11.5, loc="left")
    if not isinstance(arm, dict) or "a" not in arm:
        status = arm.get("status", "results missing") \
            if isinstance(arm, dict) else "results missing"
        logger.warning("mediation arm not available for the %s panel: %s",
                       ztitle, status)
        ax.text(5.0, 3.0, f"n/a ({status})", ha="center", va="center",
                fontsize=11, color="#888888")
        return

    def pstyle(p):
        return ("#1a7a3c", "bold") if p < 0.05 else ("#999999", "normal")

    w, h = 2.35, 1.9
    boxes = [
        (1.7, 1.9, "Official gender\nclimate\n(higher =\nmore egalitarian)", "#eef2f8"),
        (5.0, 4.4, f"Perceived\nrestrictive norms\n({glabel.lower()},\nEB-shrunk)", "#fdf0e7"),
        (8.3, 1.9, zlabel, "#eef2f8"),
    ]
    for x, y, label, face in boxes:
        ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h,
                                   facecolor=face, edgecolor="#333333", lw=1.2))
        ax.text(x, y, label, ha="center", va="center", fontsize=10)
    ca, wa = pstyle(float(arm["p_a"]))
    ax.annotate("", xy=(3.8, 4.1), xytext=(2.8, 2.8),
                arrowprops=dict(arrowstyle="-|>", color=ca, lw=2.2))
    ax.text(2.6, 3.7, f"a = {arm['a']:+.3f}\np = {arm['p_a']:.3f}",
            fontsize=10.5, color=ca, fontweight=wa, ha="right", va="center")
    cb, wb = pstyle(float(arm["p_b"]))
    ax.annotate("", xy=(7.2, 2.8), xytext=(6.2, 4.1),
                arrowprops=dict(arrowstyle="-|>", color=cb, lw=2.2))
    ax.text(7.4, 3.7, f"b = {arm['b']:+.3f}\np = {arm['p_b']:.3f}",
            fontsize=10.5, color=cb, fontweight=wb, ha="left", va="center")
    ax.annotate("", xy=(7.1, 1.9), xytext=(2.9, 1.9),
                arrowprops=dict(arrowstyle="-|>", color="#999999", lw=1.6,
                                linestyle=(0, (4, 3))))
    ax.text(5.0, 1.35, f"direct c' = {arm['c_prime']:+.3f}",
            fontsize=10.5, color="#777777", ha="center")
    lo, hi = arm.get("ci_percentile", [float("nan"), float("nan")])
    nd = arm.get("n_valid_draws", "?")
    ax.text(5.0, 0.72,
            f"total c = {arm['c']:+.3f}   |   indirect a*b = {arm['ab']:+.4f}"
            f"   |   n = {arm['n']} communities",
            fontsize=9.5, color="#555555", ha="center")
    ax.text(5.0, 0.30,
            f"95% percentile CI [{lo:+.4f}, {hi:+.4f}]  ({nd} bootstrap draws)",
            fontsize=9.5, color="#555555", ha="center")


def fig_mediation_path_diagram(med, spec, outdir, rc):
    """Mediation path diagrams for H6, drawn from the mediation pipeline
    output (outputs/mediation/mediation_results.json) so the figure shows
    exactly what the memo's mediation section and Table 6 report: the four
    community-level arms (z1 beyond-traditional aspirations and z2 mean gap
    severity, per gender) plus the fragment-level arm.

    v1.3.0 redesign: the v1.2.0 figure drew a single pooled three-box
    diagram (climate -> norm endorsement -> aspiration share) estimated
    in-script, which (a) did not match the memo's mediation analysis and
    (b) was too cramped to read (user report 2026-12-02). One readable
    panel per arm with significance-coded paths, the indirect effect with
    its percentile bootstrap CI, and the fragment-level arm as a bottom
    strip."""
    results = (med or {}).get("results", {})
    if not results:
        logger.warning("mediation_path_diagram skipped: mediation results "
                       "empty (run mediation.py first)")
        return None
    arms = [("Women", "Beyond-traditional\naspirations\n(z1)",
             "z1 beyond-traditional aspirations", "z1_female"),
            ("Women", "Mean gap\nseverity\n(z2)",
             "z2 mean gap severity", "z2_female"),
            ("Men", "Beyond-traditional\naspirations\n(z1)",
             "z1 beyond-traditional aspirations", "z1_male"),
            ("Men", "Mean gap\nseverity\n(z2)",
             "z2 mean gap severity", "z2_male")]
    fig = plt.figure(figsize=(13.0, 11.8))
    gs = fig.add_gridspec(3, 2, height_ratios=[1.0, 1.0, 0.72],
                          hspace=0.18, wspace=0.12)
    axes = [fig.add_subplot(gs[i, j]) for i in range(2) for j in range(2)]
    for ax, (glabel, zlabel, ztitle, key) in zip(axes, arms):
        _mediation_panel(ax, results.get(key), glabel, zlabel, ztitle)

    axf = fig.add_subplot(gs[2, :])
    axf.set_xlim(0, 10)
    axf.set_ylim(0, 3.4)
    axf.axis("off")
    axf.set_title("Fragment-level arm (b-path re-estimated on all classified "
                  "fragments; cluster-robust by community; mediator = women's "
                  "perceived restrictive norms)", fontsize=10.5, loc="left")
    fl = results.get("fragment_level", {})
    y = 2.55
    for key, label in (("asp", "Aspiration arm"),
                       ("wide_gap", "Wide-gap arm")):
        arm = fl.get(key)
        if not isinstance(arm, dict) or "climate_coef" not in arm:
            axf.text(0.1, y, f"{label}: n/a", fontsize=10, color="#888888")
            y -= 1.3
            continue
        both = float(arm["climate_p"]) < 0.05 and float(arm["mediator_p"]) < 0.05
        color = "#1a7a3c" if both else "#555555"
        weight = "bold" if both else "normal"
        note = "  (both paths p < 0.05)" if both else "  (ns)"
        axf.text(0.1, y,
                 f"{label} ({arm['n_fragments']} fragments in "
                 f"{arm['n_clusters']} communities, prevalence "
                 f"{arm['prevalence']:.3f}):",
                 fontsize=10, color="#333333")
        axf.text(0.1, y - 0.62,
                 f"climate {arm['climate_coef']:+.4f} "
                 f"(p = {arm['climate_p']:.3f})    mediator "
                 f"{arm['mediator_coef']:+.4f} (p = {arm['mediator_p']:.3f})"
                 f"{note}",
                 fontsize=10, color=color, fontweight=weight)
        y -= 1.3

    ps = []
    for key in ("z1_female", "z2_female", "z1_male", "z2_male"):
        arm = results.get(key)
        if isinstance(arm, dict) and "a" in arm:
            ps += [float(arm["p_a"]), float(arm["p_b"])]
    if ps:
        if min(ps) >= 0.05:
            verdict = (f"smallest path p = {min(ps):.3f}: no community-level "
                       "path is significant")
        else:
            verdict = f"smallest path p = {min(ps):.3f}"
        fig.text(0.5, 0.012,
                 "Community-level OLS path models with country fixed effects "
                 "and opportunity + connectivity controls; bootstrap "
                 f"percentile CIs, 5,000 draws; {verdict}.",
                 ha="center", fontsize=9, color="#555555")
    fig.suptitle(f"Gender climate, perceived gender "
                 "norms and aspirations: mediation (H6, pipeline mediation "
                 "results)", fontsize=13)
    return save_figure(fig, outdir, spec, rc["dpi"])

# <%GTREE 2.10 fig 10: female vs male gender comparison (v1.1.0)%>
def fig_gender_comparison(analysis, spec, outdir, rc):
    """Female vs male paired scatter per memo index with the 45-degree line:
    the distance from the line IS the gender difference (above the line =
    women's index higher). Annotated with the cross-gender Spearman
    agreement (do women's and men's fragments rank communities the same
    way?). Panels whose per-gender columns are missing show n/a and are
    skipped with a warning. v1.1.1: falls back to a single color when the
    analysis table has no country column (defensive; main() also guards
    the merge that used to rename it)."""
    items = rc.get("gender_comparison_indices", [])
    n = len(items)
    if not n:
        logger.warning("fig 10 skipped: gender_comparison_indices empty")
        return None
    ncol = 3 if n > 3 else n
    nrow = int(np.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol,
                             figsize=(4.6 * ncol, 4.2 * nrow),
                             squeeze=False)
    for ax, item in zip(axes.flat, items):
        col, label = item["column"], item["label"]
        f_col, m_col = f"{col}_female", f"{col}_male"
        if f_col not in analysis.columns or m_col not in analysis.columns:
            ax.axis("off")
            ax.set_title(f"{label}: n/a (memo table lacks per-gender "
                         "columns)", fontsize=8)
            logger.warning("fig 10 panel '%s' skipped: %s / %s not in the "
                           "analysis table (needs build_memo_indices v1.3.0)",
                           label, f_col, m_col)
            continue
        d = analysis.dropna(subset=[f_col, m_col])
        if not len(d):
            ax.axis("off")
            ax.set_title(f"{label}: n/a (no complete pairs)", fontsize=8)
            continue
        if "country" in d.columns:
            groups = list(d.groupby("country"))
        else:
            groups = [("all communities", d)]
        for country, g in groups:
            ax.scatter(g[m_col], g[f_col], s=40, alpha=0.85, edgecolors="white",
                       color=rc["country_colors"].get(country, "gray"), label=country)
        lim = [min(d[f_col].min(), d[m_col].min()),
               max(d[f_col].max(), d[m_col].max())]
        pad = 0.05 * (lim[1] - lim[0] if lim[1] > lim[0] else 1.0)
        ax.set_xlim(lim[0] - pad, lim[1] + pad)
        ax.set_ylim(lim[0] - pad, lim[1] + pad)
        ax.plot([lim[0] - pad, lim[1] + pad], [lim[0] - pad, lim[1] + pad],
                ls="--", color="#999999", lw=1.0)
        if d[f_col].nunique() >= 2 and d[m_col].nunique() >= 2:
            rho, p = stats.spearmanr(d[f_col], d[m_col])
            txt = f"rho = {rho:.2f} (p = {p:.3f})"
        else:
            txt = "rho = n/a"
        ax.text(0.02, 0.02, f"{txt}   n = {len(d)}",
                transform=ax.transAxes, va="bottom", fontsize=8.5,
                fontweight="bold",
                bbox=dict(facecolor="white", edgecolor="#cccccc", alpha=0.9))
        ax.set_xlabel("Men's fragments", fontsize=9)
        ax.set_ylabel("Women's fragments", fontsize=9)
        ax.set_title(label, fontsize=10)
        ax.grid(alpha=0.25, ls=":")
    for ax in axes.flat[n:]:
        ax.axis("off")
    if n >= 2:
        handles = [plt.Line2D([], [], marker="o", ls="", color=c, label=k)
                   for k, c in rc["country_colors"].items()]
        axes.flat[0].legend(handles=handles, fontsize=7, loc="upper left",
                            framealpha=0.9)
    fig.suptitle("Women's vs men's fragments per community index: distance "
                 "from the diagonal = gender difference", fontsize=11, y=1.01)
    fig.tight_layout()
    return save_figure(fig, outdir, spec, rc["dpi"])

# <%GTREE 2.11 official-scores validation correlation table%>
def correlate(x, y):
    """Pearson and Spearman correlation with p-values (complete pairs only).
    v1.0.1: constant vectors and n < 3 write None (Spearman undefined)."""
    ok = x.notna() & y.notna()
    x, y = x[ok], y[ok]
    if x.nunique() < 2 or y.nunique() < 2:
        return {"pearson_r": None, "pearson_p": None, "spearman_rho": None, "spearman_p": None, "n": int(ok.sum())}
    if ok.sum() < 3:
        return {"pearson_r": None, "pearson_p": None,
                "spearman_rho": None, "spearman_p": None, "n": int(ok.sum())}
    pr, pp = stats.pearsonr(x, y)
    sr, sp = stats.spearmanr(x, y)
    return {"pearson_r": round(pr, 4), "pearson_p": round(pp, 4),
            "spearman_rho": round(sr, 4), "spearman_p": round(sp, 4), "n": len(x)}


def run_official_crosscheck(analysis, outdir, rc):
    """Validation correlation table, official Lopez & Frelat scores vs our
    text-based indices and outcomes. Per-pair complete cases (v1.0.0 fix).
    v1.0.2: sign-flip warning only for STRONGLY negative climate-vs-
    endorsement correlations. v1.1.0: also correlates the official axes with
    the PER-GENDER indices and the female-minus-male gender-difference
    columns (rows only appear when the memo table carries them)."""
    text_indices = ["norm_endorsement", "shrunk_egalitarian_share",
                    "shrunk_restrictive_share", "norm_consensus", "norm_flux",
                    "norm_prevalence", "norm_rigidity"]
    gendered_indices = []
    for g in rc.get("gender_values", ["female", "male"]):
        gendered_indices += [f"norm_endorsement_{g}",
                             f"shrunk_egalitarian_share_{g}",
                             f"shrunk_restrictive_share_{g}",
                             f"norm_prevalence_{g}",
                             f"norm_rigidity_{g}"]
    outcomes = ["shrunk_aspiration_share", "mean_gap_severity", "wide_gap_share",
                "gap_prevalence", "gap_intensity"]
    gendered_outcomes = []
    for g in rc.get("gender_values", ["female", "male"]):
        gendered_outcomes += [f"shrunk_aspiration_share_{g}",
                              f"mean_gap_severity_{g}", f"wide_gap_share_{g}",
                              f"gap_prevalence_{g}", f"gap_intensity_{g}"]
    differences = ["egalitarian_share_gender_difference",
                   "restrictive_share_gender_difference",
                   "aspiration_share_gender_difference",
                   "wide_gap_share_gender_difference",
                   "mean_gap_severity_gender_difference",
                   "norm_endorsement_gender_difference",
                   "norm_prevalence_gender_difference",
                   "norm_rigidity_gender_difference",
                   "gap_prevalence_gender_difference",
                   "gap_intensity_gender_difference"]
    text_indices = [c for c in text_indices + gendered_indices
                    if c in analysis.columns]
    outcomes = [c for c in outcomes + gendered_outcomes + differences
                if c in analysis.columns]
    rows = []
    for x in ["off_gender_climate", "off_opportunity", "off_connectivity"]:
        if x not in analysis.columns:
            continue
        for y in text_indices + outcomes:
            r = correlate(analysis[x], analysis[y])
            rows.append({"x": x, "y": y, **r})
    corr_df = pd.DataFrame(rows)
    corr_df.to_csv(outdir / "official_validation_correlations.csv", index=False)
    threshold = float(rc.get("sign_flip_warning_threshold", -0.3))
    for _, row in corr_df.iterrows():
        if row["x"] == "off_gender_climate" and row["y"] == "norm_endorsement" \
                and row["spearman_rho"] is not None \
                and float(row["spearman_rho"]) < threshold:
            logger.warning("official climate vs norm endorsement correlation is "
                           "strongly negative (rho = %s): a weak negative is the "
                           "expected direction (higher official climate = more "
                           "egalitarian; higher endorsement = more traditional); "
                           "check the a-priori sign alignment for a PC sign flip",
                           row["spearman_rho"])
    return corr_df


#! <%GTREE 3 main%>
def main(configs):
    """Main: load inputs, resolve endorsement columns, run config-driven
    figure loop."""
    logger.info("running main method...")
    rc = configs["run_time_config"]
    outdir = Path(configs["project_dir"] / configs["directories"]["output_subdir"])
    outdir.mkdir(parents=True, exist_ok=True)
    paths = configs["paths"]
    variant = rc.get("coverage_variant", "conservative")

    flat_path = Path(paths["flat_inference"]) if "flat_inference" in paths else None
    if flat_path is None or not flat_path.exists():
        logger.warning("flat inference results missing -> network/endorsement "
                       "figures skipped")
        flat = None
    else:
        flat = pd.read_csv(flat_path)

    memo_master_path = Path(paths["memo_indices_master"]) \
        if "memo_indices_master" in paths else None
    if memo_master_path is not None and memo_master_path.exists():
        memo_master = pd.read_csv(memo_master_path)
        memo_master = memo_master[~memo_master["community_code"].isin(
            rc["exclude_communities"])]
    else:
        logger.warning("memo indices master table missing -> figures 02-04, "
                       "06-07, 10 partially skipped")
        memo_master = None

    official = None
    if "lopez_official_scores" in paths and Path(paths["lopez_official_scores"]).exists():
        official = pd.read_csv(paths["lopez_official_scores"]).rename(
            columns={"gender_climate": "off_gender_climate",
                     "opportunity": "off_opportunity",
                     "connectivity": "off_connectivity"})
    else:
        logger.warning("lopez_official_scores.csv missing -> figures 08-09 and "
                       "official crosscheck skipped")

    # mediation pipeline results (fig 09, v1.3.0): configured path with the
    # standard outputs location as fallback
    med = None
    med_path = Path(paths["mediation_results"]) if "mediation_results" in paths \
        else configs["project_dir"] / "outputs" / "mediation" / "mediation_results.json"
    if med_path.exists():
        with open(med_path, encoding="utf-8") as fh:
            med = json.load(fh)
        logger.info("mediation results read from %s", med_path)
    else:
        logger.warning("mediation_results.json missing -> figure 09 skipped "
                       "(run mediation.py first)")

    # endorsement columns: prefer the memo table (build_memo_indices v1.3.0),
    # fall back to in-script computation from the flat inference results
    endo = None
    endo_computed = endorsement_scores(flat, rc) if flat is not None else None
    if memo_master is not None:
        endo_cols = [c for c in memo_master.columns
                     if c.startswith("norm_endorsement")]
        if endo_cols:
            endo = memo_master[["community_code"] + endo_cols].copy()
            logger.info("norm endorsement columns read from the memo table "
                        "(build_memo_indices v1.3.0+): %s", endo_cols)
        elif endo_computed is not None:
            endo = endo_computed
            logger.info("memo table has no endorsement columns -> computed "
                        "in-script from the flat inference results (fallback)")
    else:
        endo = endo_computed

    cmp_df = None
    if official is not None and "lopez_reproduced_pcs" in paths and \
            Path(paths["lopez_reproduced_pcs"]).exists():
        repro = pd.read_csv(paths["lopez_reproduced_pcs"])
        cmp_df = repro.merge(official, on="community_code")

    # analysis table: memo indices + endorsement + official scores
    analysis = None
    if memo_master is not None and endo is not None:
        analysis = memo_master.merge(endo, on="community_code", how="left",
                                     suffixes=("", "_endo"))
        if official is not None:
            # v1.1.1: lopez_official_scores.csv also carries country (and
            # region); merging it as-is silently renamed the analysis
            # table's own country column to country_x/country_y and
            # crashed fig 10. The memo table is the authority for
            # community metadata, so drop the overlapping columns before
            # merging (logged).
            overlap = [c for c in official.columns
                       if c in analysis.columns and c != "community_code"]
            if overlap:
                logger.info("dropping overlapping column(s) %s from the "
                            "official scores before merging the analysis "
                            "table", overlap)
            analysis = analysis.merge(
                official.drop(columns=overlap), on="community_code",
                how="left")
        run_official_crosscheck(analysis, outdir, rc)

    def builders(spec):
        func = spec["function"]
        if func == "community_indices":
            return fig_community_indices(memo_master, spec, outdir, rc) if memo_master is not None else None
        if func == "norm_consensus":
            return fig_norm_consensus(memo_master, spec, outdir, rc) if memo_master is not None else None
        if func == "norm_flux":
            return fig_norm_flux(memo_master, spec, outdir, rc) if memo_master is not None else None
        if func == "cooccurrence_network":
            return fig_cooccurrence_network(flat, spec, outdir, rc) if flat is not None else None
        if func == "correlation_heatmap":
            # v1.2.0: prefer the analysis table (memo + official scores) so
            # the heatmap carries the official climate/opportunity/
            # connectivity rows; fall back to the memo table alone
            heat_df = analysis if analysis is not None else memo_master
            return fig_correlation_heatmap(heat_df, spec, outdir, rc) if heat_df is not None else None
        if func == "norm_endorsement_vs_gap":
            return fig_norm_endorsement_vs_gap(endo, memo_master, spec, outdir, rc) \
                if (endo is not None and memo_master is not None) else None
        if func == "lopez_official_validation":
            return fig_lopez_official_validation(analysis, cmp_df, spec, outdir, rc) \
                if (analysis is not None and official is not None) else None
        if func == "mediation_path_diagram":
            return fig_mediation_path_diagram(med, spec, outdir, rc) \
                if med is not None else None
        if func == "gender_comparison":
            return fig_gender_comparison(analysis, spec, outdir, rc) \
                if analysis is not None else None
        raise KeyError(f"Unknown figure function '{func}' in config")

    produced = {}
    for spec in rc["figures"]:
        out = builders(spec)
        if out is None:
            logger.warning("figure %s (%s) skipped: required inputs missing",
                           spec["number"], spec["name"])
        produced[f"fig{spec['number']}_{spec['name']}"] = str(out) if out else None
    with open(outdir / "memo_figures_index.json", "w", encoding="utf-8") as fh:
        json.dump({"figures": produced,
                   "configs_used": {"generic": str(configs["generic_config_file"]),
                                    "specific_config": str(configs["specific_config_file"])}},
                  fh, indent=2, default=str)
    logger.info("memo_figures done -> %s", outdir)


if __name__ == "__main__":
    configs = load_and_validate_configs()
    main(configs)
    if _HAS_SRC:
        log_run_completion(configs["project_dir"], "memo_figures",
                           Path(str(configs["specific_config_file"])).name)

#============================   End Of File   ================================
