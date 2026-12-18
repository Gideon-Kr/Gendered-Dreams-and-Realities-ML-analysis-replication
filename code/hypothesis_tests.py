#<%REGION File header%>
#=============================================================================
# File      : hypothesis_tests.py
# Author    : Gideon Kruseman (info@gkruseman.nl)
# Version   : 0.3.0
# Date      : 2026-11-30
# Change log:
#        Date     : 2026-11-30
#        Version  : 0.3.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Expert-methods adoption (analysis plan v2.0.4,
#                    amendment e, from the domain experts' methods
#                    document methods_of_analysis_nov26_SH.md; recorded
#                    before reading the fresh rerun results). Three new
#                    test series on the same bootstrap-CI + BH backbone:
#                    (1) H7 PER-TYPE ASPIRATION COMPOSITIONS: the ASP
#                    ILR coordinates (coda_transforms, Helmert basis,
#                    canonical part order per the amendment) tested
#                    against the adopted x per gender - the CoDA-
#                    consistent version of the experts' per-type
#                    aspiration-share table, raw shares never tested;
#                    the coda_transformed_<variant>.csv table is merged
#                    per variant via paths.coda_transformed_by_variant
#                    (nested dict resolved against the project dir
#                    in-script, the v0.2.3 convention; floor5 maps to the
#                    conservative file because floor5 reuses the
#                    conservative Step A master table; missing coda file
#                    -> H7 rows report a needs-coda status, other series
#                    unaffected);
#                    (2) H8 NORM PREVALENCE/RIGIDITY: the build_memo_indices
#                    v1.4.0 constructs (prevalence = confirming+nuancing
#                    share; rigidity = confirming share among present;
#                    CoDA sensitivity = coda logit companions in
#                    coda_validation_pairs.csv), per gender and as
#                    gender differences;
#                    (3) H9 GAP PREVALENCE/INTENSITY: gap prevalence
#                    (wide+small share) and intensity (wide share among
#                    gap-expressing fragments), per gender and as gender
#                    differences (the experts' hypotheses iii/iv
#                    indicators b/c).
#                    Paired tests extended with the four new memo indices
#                    (P1_norm_prevalence, P1_norm_rigidity,
#                    P1_gap_prevalence, P1_gap_intensity). The grid is
#                    BH-adjusted across all rows per variant as before;
#                    H7-H9 are labelled exploratory expert extensions in
#                    the plan amendment.
#        Date     : 2026-11-30
#        Version  : 0.2.3
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Bug fix (found in the 2026-11-30 rerun results): the
#                    per-variant memo index tables
#                    (paths.memo_indices_master_by_variant) were silently
#                    NOT merged for the inclusive and floor5 tracks - the
#                    run report showed memo_indices_table_used=false, the
#                    H6 series reported outcome-column-missing and the P1
#                    paired tests paired-columns-missing. Root cause:
#                    load_project_configs resolves only FLAT string
#                    entries of the paths section against the project
#                    dir; values inside the by-variant dict stayed
#                    relative, so the Path(...).exists() check failed
#                    whenever the script was launched from a working
#                    directory other than the project dir (the
#                    conservative track used the flat resolved
#                    memo_indices_master key and was unaffected).
#                    run_variant now resolves the memo path against the
#                    project dir before the exists() check, for both
#                    the by-variant entries and the flat fallback.
#        Date     : 2026-11-30
#        Version  : 0.2.2
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Support-floor sensitivity track (RQ4, user request
#                    "run on the more conservative floor 5 indices and
#                    compare"): a coverage variant may name a MEMO-table
#                    variant while reusing a master-table coverage via the
#                    new paths.master_variant_map (e.g. "floor5" ->
#                    conservative Step A table + the build_memo_indices
#                    v1.3.1 community_master_table_floor5.csv memo table
#                    via memo_indices_master_by_variant). H1-H5 outcomes
#                    are unchanged across such variants; the H6
#                    gender-difference series and the paired Wilcoxon
#                    tests run on the floor-5 per-gender indices, so the
#                    floor 3 (primary, exploratory) vs floor 5
#                    (conservative) comparison is one results table per
#                    track. The mapped master variant is logged and
#                    recorded in the run report (master_variant key).
#        Date     : 2026-11-30
#        Version  : 0.2.1
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Real-run adequacy review fixes (three issues found in
#                    the 2026-11-30 results): (1) the (B) context-
#                    controlled arm produced NO results: context_controlled
#                    fitted the OLS on the full 60-row frame including
#                    NaN outcomes, so every residual was NaN and
#                    r_context_controlled came out empty for all 16 tests;
#                    it now uses complete cases only (x, y, country and
#                    the context controls), and refuses with a warning when
#                    the country fixed effects + controls leave too few
#                    degrees of freedom (n_complete < n_params + 3, e.g.
#                    the n=15 gap-difference tests with 10 country
#                    dummies); (2) the primary correlation was Pearson,
#                    but analysis plan section 4 pre-specifies Spearman as
#                    the primary (robust to small n, no normality
#                    assumption) with Pearson as sensitivity: the method
#                    is now the correlation_method config key (default
#                    spearman) and is recorded in the results table and
#                    the run report; (3) the coverage dual track (plan
#                    section 0, binding for section 4): the script now
#                    runs the whole test grid for every variant in
#                    run_time_config.coverage_variants (default
#                    ["conservative"] = previous behaviour), merging the
#                    matching memo index table per variant via
#                    paths.memo_indices_master_by_variant (fallback:
#                    paths.memo_indices_master); the FIRST variant writes
#                    the standard filenames, every variant also writes
#                    hypothesis_tests_results_<variant>.csv /
#                    gender_paired_tests_<variant>.csv; the inclusive
#                    track is the plan's coverage-robustness column.
#        Date     : 2026-11-30
#        Version  : 0.2.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Gender-difference tests (user request "differences by
#                    gender"): (1) the memo index table
#                    (paths.memo_indices_master, build_memo_indices v1.3.0+)
#                    is merged into the analysis table when configured, so
#                    the H6 series can test the female-minus-male
#                    gender-difference columns against the adopted x
#                    (does the gender gap close in more egalitarian
#                    communities?); (2) new paired_tests block: Wilcoxon
#                    signed-rank tests of women's vs men's community
#                    indices over the same communities (paired by
#                    community), written to gender_paired_tests.csv with
#                    medians, mean paired difference and the test p-value;
#                    guards for missing columns, < 5 complete communities
#                    and zero paired differences. Existing H1-H5 tests are
#                    unchanged.
#        Date     : 2026-11-25
#        Version  : 0.1.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : initial draft, analysis layer H1-H5 correlation tests
r"""
Analysis layer Step C (H1-H6): cross-community correlations with bootstrap
CIs, context-controlled (B) residualized associations, FDR control, and
pattern-detection (C) outputs feeding the visualizations, plus (v0.2.0)
the gender-difference tests: H6 correlations of the female-minus-male index
differences against the adopted x, and paired Wilcoxon signed-rank tests of
women's vs men's indices. v0.2.1: Spearman primary (plan section 4),
complete-case (B) arm, and the coverage dual track (conservative main text,
inclusive coverage-robustness). v0.2.2: support-floor sensitivity variants
(floor5) reuse a master-table coverage via paths.master_variant_map.
v0.3.0: H7 per-type ASP ILR tests (coda_transformed merge), H8 norm
prevalence/rigidity and H9 gap prevalence/intensity tests on the
build_memo_indices v1.4.0 constructs (expert-methods adoption, plan v2.0.4
amendment e). Note the division of labour: linear regressions as such are
the team's Stata layer; this script provides the bootstrap-correlation
backbone and the inputs for figure set 4.4.
"""
#        Remarks   :
r"""
(no remarks yet)
"""

#! <%GTREE 0 Documentation%>
#! <%GTREE 0.1 purpose%>
# Test H1-H6 on the community master table: (A) cross-community correlation
# with 95% bootstrap CIs; (B) associations net of country fixed effects and
# context controls; (C) per-country/-region pattern output for figure 5.
# v0.2.0: H6 gender-difference columns from the memo index table and paired
# female-vs-male Wilcoxon tests. v0.2.1: Spearman primary, complete-case (B)
# arm, coverage dual track (coverage_variants). v0.2.2: floor-5 support
# sensitivity track (master_variant_map). v0.3.0: H7 ASP ILR per-type tests
# (coda_transformed merge) + H8/H9 expert-construct tests.

#! <%GTREE 0.2 requirements%>
# Python 3.10+; numpy, pandas, statsmodels, scipy (Wilcoxon).

#! <%GTREE 0.3 datainput%>
#! <%GTREE 0.3.1 Configuration Files%>
# config/hypothesis_tests_config.json ->
# config/specific_config/hypothesis_tests_specific.json

#! <%GTREE 0.3.2 Data files%>
# Step A outputs (master_table.py), community metadata (context controls)
# outputs/memo_indices/community_master_table.csv (memo index table with the
#     per-gender indices and gender-difference columns; optional path key
#     memo_indices_master in the specific config; per-variant override via
#     memo_indices_master_by_variant)
# paths.master_variant_map (v0.2.2): coverage variant -> Step A variant to
#     reuse for the master table (e.g. floor5 -> conservative); variants not
#     in the map read community_analysis_<variant>.csv as before.
# outputs/coda/coda_transformed_<variant>.csv (v0.3.0: merged via
#     paths.coda_transformed_by_variant, fallback paths.coda_transformed;
#     supplies the ilr_asp_* columns for the H7 per-type ASP tests)

#! <%GTREE 0.4 output%>
# outputs/hypothesis_tests/hypothesis_tests_results.csv  (primary variant:
#     test, r, CI, p, BH p, r_context_controlled; = first coverage variant)
# outputs/hypothesis_tests/hypothesis_tests_results_<variant>.csv (every
#     variant in coverage_variants, v0.2.1 coverage dual track)
# outputs/hypothesis_tests/gender_paired_tests.csv       (primary variant)
# outputs/hypothesis_tests/gender_paired_tests_<variant>.csv (every variant)
# outputs/hypothesis_tests/hypothesis_tests_report.json

#! <%GTREE 0.5 code structure%>
# 2.1 bootstrap correlation -> 2.2 residualized (B) analysis -> 2.3 BH FDR
# -> 2.4 paired gender Wilcoxon tests -> 3 main loops over the H1-H6 test
# grid per coverage variant
#=============================================================================
#<%/REGION File header%>
#! <%GTREE 1 initialization%>
#! <%GTREE 1.1 import libraries%>
import argparse
import json
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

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
        "seed": 42, "n_bootstrap": 5000,
        "x_col": "lopez_gender_climate", "coverage_variant": "conservative",
        "coverage_variants": ["conservative"],
        "correlation_method": "spearman",
        "country_fixed_effects": True, "context_controls": [],
        # outcome map: hypothesis -> {label, column, genders}
        "tests": {
            "H1_asp_beyond_female": {"y": "asp_beyond_female", "gender": "all"},
            "H1_asp_beyond_male": {"y": "asp_beyond_male", "gender": "all"},
            "H2_alignment": {"y": "asp_alignment", "gender": "all"},
            "H3_gap_severity_female": {"y": "gap_mean_eb_female", "gender": "all"},
            "H3_gap_severity_male": {"y": "gap_mean_eb_male", "gender": "all"},
            "H3_gap_likelihood_female": {"y": "gap_any_arm2_female", "gender": "all"},
            "H3_gap_likelihood_male": {"y": "gap_any_arm2_male", "gender": "all"},
            "H4_gap_gender_difference": {"y": "gap_gender_difference", "gender": "all"},
            "H5_perceived_norms_female": {"y": "mediator_female_eb", "gender": "all"},
            "H5_perceived_norms_male": {"y": "mediator_male_eb", "gender": "all"},
            "H6_egalitarian_share_gender_difference": {"y": "egalitarian_share_gender_difference", "gender": "all"},
            "H6_restrictive_share_gender_difference": {"y": "restrictive_share_gender_difference", "gender": "all"},
            "H6_aspiration_share_gender_difference": {"y": "aspiration_share_gender_difference", "gender": "all"},
            "H6_gap_severity_gender_difference": {"y": "mean_gap_severity_gender_difference", "gender": "all"},
            "H6_gap_wide_share_gender_difference": {"y": "wide_gap_share_gender_difference", "gender": "all"},
            "H6_endorsement_gender_difference": {"y": "norm_endorsement_gender_difference", "gender": "all"},
            # ---- v0.3.0 expert-methods series (plan v2.0.4 amendment e) ----
            # H7: per-type ASP compositions as ILR coordinates (CoDA; the
            # canonical part order fixes the Helmert contrasts per gender)
            "H7_asp_ilr_female_0": {"y": "ilr_asp_female_0", "gender": "female"},
            "H7_asp_ilr_female_1": {"y": "ilr_asp_female_1", "gender": "female"},
            "H7_asp_ilr_female_2": {"y": "ilr_asp_female_2", "gender": "female"},
            "H7_asp_ilr_female_3": {"y": "ilr_asp_female_3", "gender": "female"},
            "H7_asp_ilr_female_4": {"y": "ilr_asp_female_4", "gender": "female"},
            "H7_asp_ilr_male_0": {"y": "ilr_asp_male_0", "gender": "male"},
            "H7_asp_ilr_male_1": {"y": "ilr_asp_male_1", "gender": "male"},
            "H7_asp_ilr_male_2": {"y": "ilr_asp_male_2", "gender": "male"},
            "H7_asp_ilr_male_3": {"y": "ilr_asp_male_3", "gender": "male"},
            "H7_asp_ilr_male_4": {"y": "ilr_asp_male_4", "gender": "male"},
            # H8: norm prevalence (confirming+nuancing share) and rigidity
            # (confirming share among present) - build_memo_indices v1.4.0
            "H8_norm_prevalence_female": {"y": "norm_prevalence_female", "gender": "female"},
            "H8_norm_prevalence_male": {"y": "norm_prevalence_male", "gender": "male"},
            "H8_norm_prevalence_gender_difference": {"y": "norm_prevalence_gender_difference", "gender": "all"},
            "H8_norm_rigidity_female": {"y": "norm_rigidity_female", "gender": "female"},
            "H8_norm_rigidity_male": {"y": "norm_rigidity_male", "gender": "male"},
            "H8_norm_rigidity_gender_difference": {"y": "norm_rigidity_gender_difference", "gender": "all"},
            # H9: gap prevalence (wide+small share) and intensity (wide
            # share among gap-expressing fragments)
            "H9_gap_prevalence_female": {"y": "gap_prevalence_female", "gender": "female"},
            "H9_gap_prevalence_male": {"y": "gap_prevalence_male", "gender": "male"},
            "H9_gap_prevalence_gender_difference": {"y": "gap_prevalence_gender_difference", "gender": "all"},
            "H9_gap_intensity_female": {"y": "gap_intensity_female", "gender": "female"},
            "H9_gap_intensity_male": {"y": "gap_intensity_male", "gender": "male"},
            "H9_gap_intensity_gender_difference": {"y": "gap_intensity_gender_difference", "gender": "all"}
        },
        # paired female-vs-male Wilcoxon signed-rank tests over communities
        "paired_tests": {
            "P1_egalitarian_share": {"index": "shrunk_egalitarian_share"},
            "P1_restrictive_share": {"index": "shrunk_restrictive_share"},
            "P1_aspiration_share": {"index": "shrunk_aspiration_share"},
            "P1_wide_gap_share": {"index": "wide_gap_share"},
            "P1_mean_gap_severity": {"index": "mean_gap_severity"},
            "P1_norm_endorsement": {"index": "norm_endorsement"},
            "P1_norm_prevalence": {"index": "norm_prevalence"},
            "P1_norm_rigidity": {"index": "norm_rigidity"},
            "P1_gap_prevalence": {"index": "gap_prevalence"},
            "P1_gap_intensity": {"index": "gap_intensity"}
        }
    }
}


def load_and_validate_configs():
    """Load and validate all configuration files for script."""
    logger.info("Loading and validating configurations...")
    parser = argparse.ArgumentParser(description="H1-H6 correlation tests with bootstrap CIs")
    parser.add_argument("--project-dir", required=True)
    args = parser.parse_args()
    if _HAS_SRC:
        return load_project_configs(args.project_dir, "hypothesis_tests",
                                    defaults={(("run_time_config", k)): v for k, v in DEFAULTS["run_time_config"].items()})
    raise RuntimeError("src.data_engineering.project_config not available")

#! <%GTREE 1.6 manage warnings%>
import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning)

#! <%GTREE 2 functions%>

# <%GTREE 2.1 bootstrap Pearson/Spearman correlation with CI%>
def bootstrap_corr(x, y, n_boot, rng, method="pearson"):
    """Correlation with community-resampling bootstrap CI (memo Section 4).
    v0.2.1: the method is configurable (correlation_method, default
    spearman per plan section 4: robust to the small n, no normality
    assumption); Pearson remains the sensitivity alternative."""
    ok = np.isfinite(x) & np.isfinite(y)
    from scipy.stats import pearsonr, spearmanr
    f = pearsonr if method == "pearson" else spearmanr
    r, p = f(x[ok], y[ok]) if ok.sum() > 2 else (np.nan, np.nan)
    n = len(x[ok])
    idx = rng.integers(0, n, size=(n_boot, n))
    draws = np.array([f(x[ok][i], y[ok][i])[0] for i in idx])
    ci = (np.nanpercentile(draws, 2.5), np.nanpercentile(draws, 97.5))
    return float(r), float(p), ci

# <%GTREE 2.2 context-controlled (B) analysis: residualized association%>
def context_controlled(df, xcol, ycol, rc):
    """Association net of country FE + context controls (OLS on residuals).
    v0.2.1: complete cases only. The v0.2.0 version fitted the OLS on the
    full frame including NaN outcomes, so the residuals were all NaN and
    r_context_controlled was empty for every test. Also refuses with a
    warning when the design leaves too few degrees of freedom."""
    controls = [c for c in rc.get("context_controls", []) if c in df.columns]
    need = [xcol, ycol] + controls
    if rc.get("country_fixed_effects", True) and "country" in df.columns:
        need.append("country")
    d = df.dropna(subset=[c for c in need if c in df.columns])
    X = pd.DataFrame(index=d.index)
    if rc.get("country_fixed_effects", True) and "country" in d.columns:
        X = pd.get_dummies(d[["country"]], drop_first=True)
    for c in controls:
        X[c] = d[c]
    X = sm.add_constant(X).astype(float)
    if len(d) < X.shape[1] + 3:
        logger.warning("(B) context-controlled association for %s: %d complete "
                       "communities vs %d design parameters (country FE + "
                       "controls) - too few degrees of freedom, not estimated",
                       ycol, len(d), X.shape[1])
        return np.array([]), np.array([])
    rx = sm.OLS(d[xcol].astype(float), X).fit().resid
    ry = sm.OLS(d[ycol].astype(float), X).fit().resid
    return rx, ry

# <%GTREE 2.3 gender-difference column helper (H2, H4)%>
def alignment_column(master, rc):
    """H2: 1 - proportional overlap between women's and men's ASP profiles.
    CONFIRM: implemented once Step A ASP share columns are fixed."""
    w = master[master["gender"] == "female"]
    m = master[master["gender"] == "male"]
    merged = w.merge(m, on="community_code", suffixes=("_f", "_m"))
    asp_cols = [c for c in merged.columns if c.startswith("asp_") and c.endswith("_f")]
    if not asp_cols:
        return merged.assign(asp_alignment=np.nan)
    f = merged[[c for c in asp_cols]].to_numpy()
    mm = merged[[c.replace("_f", "_m") for c in asp_cols]].to_numpy()
    overlap = np.minimum(f, mm).sum(axis=1)
    merged["asp_alignment"] = 1 - overlap
    return merged

# <%GTREE 2.4 paired female-vs-male Wilcoxon signed-rank tests (v0.2.0)%>
def paired_gender_tests(df, rc):
    """Wilcoxon signed-rank tests of women's vs men's community indices,
    paired by community. Guards: missing memo-table columns, < 5 complete
    communities, and zero variation in the paired differences (Wilcoxon is
    undefined there). Positive mean_difference = women's index higher."""
    from scipy.stats import wilcoxon
    rows = []
    for test_id, spec in rc.get("paired_tests", {}).items():
        col = spec["index"]
        f_col, m_col = f"{col}_female", f"{col}_male"
        missing = [c for c in (f_col, m_col) if c not in df.columns]
        if missing:
            rows.append({"test_id": test_id, "index": col,
                         "status": f"paired columns missing {missing} "
                         "[needs build_memo_indices v1.3.0+ memo table]"})
            continue
        d = df.dropna(subset=[f_col, m_col])
        if len(d) < 5:
            rows.append({"test_id": test_id, "index": col, "n": len(d),
                         "status": "too few complete communities (< 5)"})
            continue
        diff = d[f_col] - d[m_col]
        base = {"test_id": test_id, "index": col, "n": len(d),
                "median_female": round(float(d[f_col].median()), 4),
                "median_male": round(float(d[m_col].median()), 4),
                "mean_difference": round(float(diff.mean()), 4)}
        try:
            stat, p = wilcoxon(d[f_col], d[m_col])
            status = "ok"
        except ValueError:
            # scipy raises when the paired differences are all zero (or the
            # sample is too small after zero removal): the test is undefined
            stat, p, status = np.nan, np.nan, "wilcoxon undefined on these pairs (e.g. all paired differences zero)"
        if status == "ok" and not np.isfinite(p):
            # newer scipy returns stat 0 / p nan for all-zero differences
            status = "wilcoxon undefined on these pairs (e.g. all paired differences zero)"
        rows.append({**base, "wilcoxon_stat": round(float(stat), 4) if np.isfinite(stat) else np.nan,
                     "wilcoxon_p": round(float(p), 4) if np.isfinite(p) else np.nan,
                     "status": status})
    return pd.DataFrame(rows)


#! <%GTREE 3 main%>
def run_variant(variant, rc, configs, outdir, rng):
    """One coverage variant of the H1-H6 grid (v0.2.1, extracted from
    main): loads the matching Step A analysis table + memo index table,
    runs (A) correlations, (B) context-controlled associations, FDR and
    the paired gender tests. v0.2.2: variants in paths.master_variant_map
    reuse the mapped Step A coverage for the master table (support-floor
    sensitivity variants like floor5 read the conservative master table
    and the floor-specific memo table). v0.3.0: also merges the
    coda_transformed table for the H7 ASP ILR tests. Returns (results,
    paired, memo_used, master_variant, coda_used)."""
    master_map = configs["paths"].get("master_variant_map", {}) or {}
    master_variant = master_map.get(variant, variant)
    if master_variant != variant:
        logger.info("[%s] reusing Step A master table of coverage variant "
                    "'%s' (paths.master_variant_map)", variant,
                    master_variant)
    step_a_dir = Path(configs["paths"]["step_a_output_dir"])
    master = pd.read_csv(step_a_dir / f"community_analysis_{master_variant}.csv")
    meta_path = configs["paths"].get("community_metadata")
    if meta_path and Path(meta_path).exists():
        master = master.merge(pd.read_csv(meta_path), on="community_code", how="left")
    by_variant = configs["paths"].get("memo_indices_master_by_variant", {}) or {}
    memo_path = by_variant.get(variant, configs["paths"].get("memo_indices_master"))
    if memo_path:
        # v0.2.3: load_project_configs resolves only flat string entries
        # of the paths section against the project dir; values inside
        # the memo_indices_master_by_variant dict stay relative, so the
        # exists() check below silently failed for the inclusive and
        # floor5 tracks when the script ran from another working dir.
        memo_file = Path(memo_path)
        if not memo_file.is_absolute():
            memo_file = Path(configs["project_dir"]) / memo_file
        memo_path = memo_file
    memo_used = False
    if memo_path and Path(memo_path).exists():
        memo = pd.read_csv(memo_path)
        drop = [c for c in ("country",) if c in memo.columns]
        memo = memo.drop(columns=drop)
        master = master.merge(memo, on="community_code", how="left")
        memo_used = True
        logger.info("[%s] memo index table merged (%d columns) for the H6 "
                    "gender-difference tests and paired tests", variant,
                    len(memo.columns))
    else:
        logger.warning("[%s] memo_indices_master not configured or missing "
                       "-> H6 gender-difference tests and paired tests "
                       "report missing columns", variant)
    # v0.3.0: coda_transformed merge for the H7 per-type ASP ILR tests
    # (nested-dict path resolved against the project dir, v0.2.3
    # convention; floor5 maps to the conservative file since it reuses
    # the conservative Step A master table)
    coda_map = configs["paths"].get("coda_transformed_by_variant", {}) or {}
    coda_rel = coda_map.get(variant, configs["paths"].get("coda_transformed"))
    coda_used = False
    if coda_rel:
        coda_file = Path(coda_rel)
        if not coda_file.is_absolute():
            coda_file = Path(configs["project_dir"]) / coda_file
        if coda_file.exists():
            coda = pd.read_csv(coda_file)
            drop = [c for c in ("country",) if c in coda.columns]
            coda = coda.drop(columns=drop)
            master = master.merge(coda, on="community_code", how="left")
            coda_used = True
            logger.info("[%s] coda_transformed table merged (%d columns) "
                        "for the H7 per-type ASP ILR tests", variant,
                        len(coda.columns))
        else:
            logger.warning("[%s] coda_transformed file missing (%s) -> H7 "
                           "per-type ASP ILR tests report missing columns "
                           "(run coda_transforms first)", variant, coda_file)
    method = rc.get("correlation_method", "spearman")
    rows = []
    for test_id, spec in rc["tests"].items():
        df = master
        if spec["y"] not in df.columns:
            hint = ("[needs coda_transforms run (ILR outcome columns)]"
                    if str(spec["y"]).startswith("ilr_")
                    else "[gate D-C ASP mapping or Step A run]")
            rows.append({"test_id": test_id,
                         "status": f"outcome column missing {hint}"})
            continue
        if df[spec["y"]].isna().all():
            rows.append({"test_id": test_id, "status": "outcome column missing [CONFIRM names]"})
            continue
        r, p, ci = bootstrap_corr(df[rc["x_col"]].to_numpy(dtype=float),
                                  df[spec["y"]].to_numpy(dtype=float),
                                  int(rc["n_bootstrap"]), rng, method=method)
        rx, ry = context_controlled(df, rc["x_col"], spec["y"], rc)
        r_b = float(np.corrcoef(rx, ry)[0, 1]) if len(rx) > 2 else np.nan
        rows.append({"test_id": test_id, "r": r, "p": p, "ci_lo": ci[0], "ci_hi": ci[1],
                     "r_context_controlled": r_b, "n": int(df[spec["y"]].notna().sum()),
                     "method": method})
    res = pd.DataFrame(rows)
    valid = res.dropna(subset=["p"])
    if len(valid):
        res.loc[valid.index, "p_bh"] = multipletests(valid["p"], method="fdr_bh")[1]
    paired = None
    if rc.get("paired_tests"):
        paired = paired_gender_tests(master, rc)
    return res, paired, memo_used, master_variant, coda_used


def main(configs):
    """Main: H1-H6 (A) correlations + (B) context-controlled + FDR + paired
    gender tests, per coverage variant (v0.2.1 coverage dual track,
    v0.2.2 support-floor sensitivity variants)."""
    logger.info("running main method...")
    rc = configs["run_time_config"]
    outdir = Path((configs["project_dir"] / configs["directories"]["output_subdir"]))
    outdir.mkdir(parents=True, exist_ok=True)
    variants = rc.get("coverage_variants") or [rc.get("coverage_variant", "conservative")]
    rng = np.random.default_rng(int(rc["seed"]))
    variant_summary = []
    for i, variant in enumerate(variants):
        logger.info("coverage variant %s (%d/%d)", variant, i + 1, len(variants))
        res, paired, memo_used, master_variant, coda_used = run_variant(
            variant, rc, configs, outdir, rng)
        res.to_csv(outdir / f"hypothesis_tests_results_{variant}.csv", index=False)
        n_paired_ok = 0
        if paired is not None:
            paired.to_csv(outdir / f"gender_paired_tests_{variant}.csv", index=False)
            n_paired_ok = int((paired.get("status") == "ok").sum())
        if i == 0:
            # backward-compatible primary filenames carry the first variant
            res.to_csv(outdir / "hypothesis_tests_results.csv", index=False)
            if paired is not None:
                paired.to_csv(outdir / "gender_paired_tests.csv", index=False)
        variant_summary.append({
            "coverage_variant": variant,
            "master_variant": master_variant,
            "n_tests": len(res),
            "n_valid_tests": int(res["p"].notna().sum()),
            "memo_indices_table_used": memo_used,
            "coda_transformed_used": coda_used,
            "n_paired_tests": len(rc.get("paired_tests", {})),
            "n_paired_tests_ok": n_paired_ok,
            "results_file": str(outdir / f"hypothesis_tests_results_{variant}.csv")})
    with open(outdir / "hypothesis_tests_report.json", "w", encoding="utf-8") as fh:
        json.dump({"coverage_variants": variants,
                   "correlation_method": rc.get("correlation_method", "spearman"),
                   "n_bootstrap": int(rc["n_bootstrap"]),
                   "variants": variant_summary,
                   "configs_used": {"generic": str(configs["generic_config_file"]),
                                    "specific_config": str(configs["specific_config_file"])}},
                  fh, indent=2, default=str)
    logger.info("hypothesis_tests done -> %s", outdir)


if __name__ == "__main__":
    configs = load_and_validate_configs()
    main(configs)
    if _HAS_SRC:
        log_run_completion(configs["project_dir"], "hypothesis_tests",
                           Path({"generic": str(configs["generic_config_file"]), "specific_config": str(configs["specific_config_file"])}["specific_config"]).name)

#============================   End Of File   ================================
