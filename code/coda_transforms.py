#<%REGION File header%>
#=============================================================================
# File      : coda_transforms.py
# Author    : Gideon Kruseman (info@gkruseman.nl)
# Version   : 1.2.0
# Date      : 2026-11-30
# Change log:
#        Date     : 2026-11-30
#        Version  : 1.2.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Expert-methods adoption (analysis plan v2.0.4,
#                    amendment e) + coverage dual track:
#                    (1) COVERAGE VARIANTS: the CoDA layer now runs for
#                    every variant in run_time_config.coverage_variants
#                    (default: coverage_variant alone = previous
#                    behaviour), writing coda_transformed_<v>.csv and
#                    coda_memo_ilr_<v>.csv per variant; the validation
#                    pairs are stacked into ONE coda_validation_pairs.csv
#                    with a new "variant" column, BH-adjusted WITHIN each
#                    variant (each variant's pair set is its own
#                    multiplicity family). Support-floor sensitivity
#                    variants (floor5) reuse a Step A master coverage via
#                    paths.master_variant_map and read their own memo
#                    table via paths.memo_indices_master_by_variant
#                    (both nested-dict path entries are resolved against
#                    the project dir HERE - load_project_configs resolves
#                    only flat path entries, the hypothesis_tests v0.2.3
#                    bug class).
#                    (2) BINARY SHARE GROUPS (plan section 2 companions
#                    for the build_memo_indices v1.4.0 constructs):
#                    binary_share_groups maps a group name to memo
#                    proportion columns (norm_prevalence, norm_rigidity,
#                    gap_prevalence, gap_intensity, pooled and per
#                    gender); each is a two-part composition (share,
#                    1 - share), ILR-transformed to the logit companion
#                    logit(share)/sqrt(2) in coda_memo_ilr_<v>.csv
#                    (ilr_<column>), and correlated with the adopted x
#                    raw AND ILR in coda_validation_pairs.csv as
#                    exploratory amendment-e rows (the CoDA sensitivity
#                    for the new constructs, same pattern as the stance
#                    pairs). Under Spearman the proportion and its logit
#                    companion give identical ranks whenever both are
#                    defined; the companion is the version that enters
#                    any Pearson/regression use per plan section 2.
#                    (3) BH NaN FIX: _bh previously let a single NaN p
#                    (exploratory rows carry no raw-share p) cascade
#                    through minimum.accumulate and blank the entire
#                    variant's BH columns - the v1.1.0 real-run
#                    coda_validation_pairs.csv has both BH columns
#                    EMPTY. NaN entries are now excluded from the
#                    ranking and stay NaN (R p.adjust convention).
#        Date     : 2026-11-30
#        Version  : 1.1.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Two real-run fixes + the pre-registered RQ1 ILR
#                    validation pairs (plan sections 2 and 3):
#                    (1) CRASH FIX: v1.0.0 indexed the already-subset
#                    CLR/ILR matrices with the full 60-row boolean mask
#                    (out.loc[ok, col] = C[ok.to_numpy(), j]), so every
#                    group with fewer complete rows than communities
#                    crashed with IndexError (real run: asp_female had 0
#                    complete rows, asp_male crashed). The matrices are
#                    assigned directly (C[:, j]) - they are already the
#                    complete-row subset.
#                    (2) ABSENT-PART SEMANTICS: v1.0.0 required ALL parts
#                    of a group to be non-NaN ("complete rows"), but the
#                    ASP share columns are NaN exactly where a category
#                    was not expressed in a community - a true ZERO share
#                    under the plan section 2 pre-commitment (multiplicative
#                    Bayes replacement of zeros). A row now transforms
#                    when at least min_complete_components parts are
#                    observed; unobserved parts enter as zero shares and
#                    go through the Bayes replacement like observed zeros.
#                    Rows with no observed parts stay NaN (no data).
#                    (3) RQ1 VALIDATION PAIRS (plan section 3, the
#                    pre-registered pairs (b) restrictiveness share and
#                    (c) egalitarian share, "computed on the transformed
#                    ILR versions where compositional"): the egalitarian-
#                    vs-restrictive stance subcomposition (pooled, female,
#                    male) is read from the memo index table, ILR-
#                    transformed (single Helmert coordinate =
#                    log(egalitarian/restrictive)/sqrt(2), the same
#                    contrast as the first ILR coordinate of the full
#                    three-part stance composition) and correlated with
#                    the adopted x (lopez_gender_climate, Spearman)
#                    alongside the raw-share correlations for the direct
#                    appendix comparison; outputs coda_memo_ilr_<variant>.csv
#                    and coda_validation_pairs.csv. ASP-group ILR
#                    coordinates vs x are added as EXPLORATORY rows
#                    (labelled, BH-adjusted together with the
#                    pre-registered rows). If ILR and raw conclusions
#                    diverge, the CoDA result prevails (plan section 2).
#        Date     : 2026-11-30
#        Version  : 1.0.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Initial version. Implements analysis plan section 2
#                    (CoDA treatment of share-based indices): centred
#                    log-ratio (CLR) for description/visualization and
#                    isometric log-ratio (ILR) coordinates for regression
#                    and correlation, plus the log total support carried
#                    alongside the coordinates. Zero handling follows the
#                    pre-committed multiplicative (Bayes) replacement.
"""
CoDA transforms of the share-based community indices: for every configured
composition group (a set of share columns that sum to a constant), the script
writes CLR components, ILR coordinates (D-1 per group, Helmert basis) and the
log total support, after multiplicative zero replacement (observed zeros AND
absent categories, v1.1.0). Net stance scores, consensus and flux are not
compositional (plan section 2) and are not transformed here. v1.1.0 also
writes the pre-registered RQ1 validation pairs on the ILR-transformed stance
composition (coda_validation_pairs.csv) next to their raw-share versions.
v1.2.0: runs per coverage variant (stacked validation pairs with a variant
column) and adds two-part logit companions for the v1.4.0 memo binary
shares (norm prevalence/rigidity, gap prevalence/intensity).
"""
#        Remarks   :
"""
Run as:
    python scripts/coda_transforms.py --project-dir C:/QDP_projects/GDR_Analysis_20261129
Output: outputs/coda/coda_transformed_<variant>.csv
        outputs/coda/coda_memo_ilr_<variant>.csv
        outputs/coda/coda_validation_pairs.csv
Downstream: hypothesis_tests and visualization read the ILR columns for
share-based regression and correlation analyses (plan sections 2, 3, 4).
"""

#! <%GTREE 0 Documentation%>
#! <%GTREE 0.1 purpose%>
# Turn share-based master-table indices into CLR components and ILR
# coordinates with explicit zero handling, so share regressions and
# correlations avoid the spurious negative correlation artifact of raw
# shares; and compute the pre-registered convergent-validation pairs
# (plan section 3) on the ILR-transformed stance composition (RQ1).
# v1.2.0: per coverage variant, plus two-part logit companions for the
# binary memo shares (norm prevalence/rigidity, gap prevalence/intensity)
# as the plan section 2 CoDA sensitivity.

#! <%GTREE 0.2 requirements%>
# Python 3.10+; pandas, numpy, scipy (Spearman/Pearson + tie-corrected p).

#! <%GTREE 0.3 datainput%>
#! <%GTREE 0.3.1 Configuration Files%>
# config/coda_transforms_config.json ->
# config/specific_config/coda_transforms_specific.json

#! <%GTREE 0.3.2 Data files%>
# outputs/master_table/community_analysis_<variant>.csv
# outputs/memo_indices/community_master_table.csv (paths.memo_indices_master;
#     stance shares for the pre-registered validation pairs)

#! <%GTREE 0.4 output%>
# outputs/coda/coda_transformed_<variant>.csv : community_code +
#     clr_<group>_<col> + ilr_<group>_<k> + log_total_<group>
# outputs/coda/coda_memo_ilr_<variant>.csv : community_code +
#     ilr_stance_<group> for each stance group (all/female/male) +
#     ilr_<column> logit companions for the binary share groups (v1.2.0)
# outputs/coda/coda_validation_pairs.csv : one row per (variant, group,
#     pair) with raw-share and ILR correlations vs the adopted x, method,
#     pair class (pre-registered/exploratory), n and BH-adjusted p
#     (v1.2.0: stacked across coverage_variants, BH within variant)

#! <%GTREE 0.5 code structure%>
# 1 initialization -> 2 CLR/ILR/zero-replacement/validation-pair functions
# -> 3 main
#=============================================================================
#<%/REGION File header%>
#! <%GTREE 1 initialization%>
#! <%GTREE 1.1 import libraries%>
import argparse
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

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
        "coverage_variants": [],          # v1.2.0: [] -> [coverage_variant]
        "zero_replacement_value": 0.01,
        "auto_group_prefixes": ["asp_female_", "asp_male_"],
        "composition_groups": {},
        "min_complete_components": 2,
        "stance_groups": {
            "all": ["shrunk_egalitarian_share", "shrunk_restrictive_share"],
            "female": ["shrunk_egalitarian_share_female",
                       "shrunk_restrictive_share_female"],
            "male": ["shrunk_egalitarian_share_male",
                     "shrunk_restrictive_share_male"]
        },
        "binary_share_groups": {},       # v1.2.0: name -> memo share columns
        "validation_x": "lopez_gender_climate",
        "validation_method": "spearman"
    }
}


def load_and_validate_configs():
    """Load and validate all configuration files for script."""
    logger.info("Loading and validating configurations...")
    parser = argparse.ArgumentParser(description="CoDA CLR/ILR transforms (plan section 2)")
    parser.add_argument("--project-dir", required=True)
    args = parser.parse_args()
    if _HAS_SRC:
        return load_project_configs(args.project_dir, "coda_transforms",
                                    defaults={(("run_time_config", k)): v for k, v in DEFAULTS["run_time_config"].items()})
    raise RuntimeError("src.data_engineering.project_config not available")

#! <%GTREE 1.6 manage warnings%>
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

#! <%GTREE 2 functions%>

# <%GTREE 2.1 multiplicative (Bayes) zero replacement%>
def replace_zeros(X, delta):
    """Multiplicative replacement: zeros become delta, non-zeros are
    renormalized so each row keeps its original total (plan section 2
    pre-commitment). v1.1.0: this is also the treatment of ABSENT
    categories (filled as zero shares before replacement)."""
    X = np.asarray(X, dtype=float)
    total = X.sum(axis=1, keepdims=True)
    zero_mask = X <= 0
    n_zero = zero_mask.sum(axis=1, keepdims=True)
    Xr = X.copy()
    Xr[zero_mask] = delta
    nz_total = np.where(zero_mask, 0.0, X).sum(axis=1, keepdims=True)
    scale = np.where(nz_total > 0, (total - delta * n_zero) / np.maximum(nz_total, 1e-12), 1.0)
    Xr = np.where(zero_mask, Xr, Xr * scale)
    return Xr

# <%GTREE 2.2 CLR and ILR (Helmert basis)%>
def clr(X):
    """Centred log-ratio components."""
    gm = np.exp(np.log(X).mean(axis=1, keepdims=True))
    return np.log(X / gm)


def ilr_helmert(X):
    """Isometric log-ratio coordinates with the standard Helmert basis
    (orthonormal, deterministic). Returns D-1 coordinates per row."""
    n_parts = X.shape[1]
    Psi = np.zeros((n_parts - 1, n_parts))
    for i in range(n_parts - 1):
        Psi[i, :i + 1] = 1.0 / np.sqrt((i + 1) * (i + 2))
        Psi[i, i + 1] = -1.0 * (i + 1) / np.sqrt((i + 1) * (i + 2))
    return clr(X) @ Psi.T

# <%GTREE 2.3 correlation helper (validation pairs)%>
def _corr(x, y, method="spearman"):
    """Spearman (default, plan section 4 convention) or Pearson correlation
    on the complete pairs, with tie-corrected p; NaN-safe."""
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3:
        return np.nan, np.nan
    f = pearsonr if method == "pearson" else spearmanr
    r, p = f(x[ok], y[ok])
    return float(r), float(p)

# <%GTREE 2.4 Benjamini-Hochberg adjustment (no statsmodels dependency)%>
def _bh(ps):
    """BH FDR adjusted p-values (same definition as
    statsmodels multipletests method='fdr_bh'). v1.2.0 fix: NaN entries
    (exploratory rows have no raw-share p) are excluded from the ranking
    and stay NaN; previously a single NaN cascaded through
    minimum.accumulate and blanked the ENTIRE variant's BH columns (the
    v1.1.0 real-run coda_validation_pairs.csv had both BH columns empty).
    Convention as in R p.adjust(na.rm = TRUE)."""
    ps = np.asarray(ps, dtype=float)
    out = np.full(ps.shape, np.nan)
    ok = np.isfinite(ps)
    n = int(ok.sum())
    if n == 0:
        return out
    p = ps[ok]
    order = np.argsort(p)
    ranked = p[order] * n / (np.arange(n) + 1)
    ranked = np.minimum.accumulate(ranked[::-1])[::-1]
    out[ok] = np.minimum(ranked, 1.0)[np.argsort(order)]
    return out

#! <%GTREE 3 main%>
def run_variant(variant, rc, configs, outdir):
    """One coverage variant of the CoDA layer (v1.2.0, extracted from
    main): transforms the master-table composition groups
    (coda_transformed_<variant>.csv), the memo stance composition and the
    binary share groups (coda_memo_ilr_<variant>.csv), and collects the
    validation-pair rows (raw vs ILR vs the adopted x) with the coverage
    variant recorded. Support-floor sensitivity variants (e.g. floor5)
    reuse a Step A master coverage via paths.master_variant_map and read
    their own memo table via paths.memo_indices_master_by_variant; both
    nested-dict path entries are resolved against the project dir HERE
    (load_project_configs resolves only flat path entries, the
    hypothesis_tests v0.2.3 bug class). Returns the list of pair rows."""
    logger.info("coverage variant '%s'", variant)
    delta = float(rc["zero_replacement_value"])
    min_cc = int(rc["min_complete_components"])
    master_map = configs["paths"].get("master_variant_map", {}) or {}
    master_variant = master_map.get(variant, variant)
    if master_variant != variant:
        logger.info("[%s] reusing Step A master table of coverage variant "
                    "'%s' (paths.master_variant_map)", variant,
                    master_variant)
    master = pd.read_csv(Path(configs["paths"]["master_table_dir"]) /
                         f"community_analysis_{master_variant}.csv")

    # ---- master-table composition groups -------------------------------
    groups = dict(rc.get("composition_groups", {}))
    for prefix in rc.get("auto_group_prefixes", []):
        cols = [c for c in master.columns if c.startswith(prefix)]
        if len(cols) >= min_cc:
            groups[prefix.rstrip("_")] = cols
    if not groups:
        logger.warning("no composition groups found: nothing to transform")
    out = master[["community_code"]].copy()
    n_transformed = 0
    for gname, cols in groups.items():
        cols = [c for c in cols if c in master.columns]
        if len(cols) < min_cc:
            logger.warning("group '%s': fewer than %d columns present, skipped",
                           gname, min_cc)
            continue
        sub = master[cols].astype(float)
        # v1.1.0: a row transforms when >= min_cc parts are OBSERVED;
        # unobserved parts are true zero shares (Bayes replacement).
        observed = sub.notna().sum(axis=1)
        ok = (observed >= min_cc) & (sub.sum(axis=1) > 0)
        if not ok.any():
            logger.warning("group '%s': no rows with >= %d observed parts, "
                           "skipped", gname, min_cc)
            continue
        X = sub[ok].fillna(0.0).to_numpy()
        n_absent = int(np.isnan(sub[ok].to_numpy()).sum())
        Xr = replace_zeros(X, delta)
        C = clr(Xr)
        Z = ilr_helmert(Xr)
        for j, col in enumerate(cols):
            out.loc[ok, f"clr_{gname}_{j}"] = C[:, j]
        for k in range(Z.shape[1]):
            out.loc[ok, f"ilr_{gname}_{k}"] = Z[:, k]
        out.loc[ok, f"log_total_{gname}"] = np.log(Xr.sum(axis=1))
        n_transformed += 1
        logger.info("group '%s': %d rows transformed (%d parts -> %d ILR "
                    "coords; %d absent parts entered as zero shares)",
                    gname, int(ok.sum()), len(cols), Z.shape[1], n_absent)
    out_path = outdir / f"coda_transformed_{variant}.csv"
    out.to_csv(out_path, index=False)
    logger.info("coda transforms done: %d groups -> %s", n_transformed,
                out_path)

    # ---- memo compositions + validation pairs --------------------------
    x_col = rc.get("validation_x", "lopez_gender_climate")
    method = rc.get("validation_method", "spearman")
    memo_by_variant = configs["paths"].get("memo_indices_master_by_variant",
                                           {}) or {}
    memo_rel = memo_by_variant.get(
        variant,
        configs["paths"].get("memo_indices_master",
                             "outputs/memo_indices/community_master_table.csv"))
    memo_path = Path(memo_rel) if Path(memo_rel).is_absolute() \
        else Path(configs["project_dir"]) / memo_rel
    if x_col not in master.columns:
        logger.warning("[%s] validation x '%s' not in the master table -> "
                       "validation pairs skipped", variant, x_col)
        return []
    rows = []
    if memo_path.exists():
        memo = pd.read_csv(memo_path)
        memo_out = memo[["community_code"]].copy()
        stance_groups = rc.get("stance_groups", DEFAULTS["run_time_config"]["stance_groups"])
        for gname, parts in stance_groups.items():
            parts = [c for c in parts if c in memo.columns]
            if len(parts) < 2:
                logger.warning("stance group '%s': fewer than 2 part columns "
                               "in the memo table, skipped", gname)
                continue
            sub = memo[parts].astype(float)
            ok = sub.notna().all(axis=1) & (sub.sum(axis=1) > 0)
            if not ok.any():
                logger.warning("stance group '%s': no complete rows, skipped",
                               gname)
                continue
            Xr = replace_zeros(sub[ok].to_numpy(), delta)
            ilr = ilr_helmert(Xr)
            memo_out.loc[ok, f"ilr_stance_{gname}"] = ilr[:, 0]
            d = memo.loc[ok, ["community_code"] + parts].merge(
                master[["community_code", x_col]], on="community_code",
                how="left")
            # single Helmert coordinate of the 2-part stance subcomposition:
            # log(egalitarian / restrictive) / sqrt(2); pair (b) reads the
            # inverted sign (higher restrictive share = lower coordinate)
            coord = ilr[:, 0]
            for pair, part, sign in (("c_egalitarian_share", parts[0], 1.0),
                                     ("b_restrictiveness_share", parts[1], -1.0)):
                r_raw, p_raw = _corr(d[part].to_numpy(dtype=float),
                                     d[x_col].to_numpy(dtype=float), method)
                r_ilr, p_ilr = _corr(sign * coord,
                                     d[x_col].to_numpy(dtype=float), method)
                rows.append({"variant": variant, "group": gname, "pair": pair,
                             "ilr_definition": "log(egalitarian_share / "
                             "restrictive_share) / sqrt(2)",
                             "n": int(np.isfinite(d[part]).sum()),
                             "r_raw_share": r_raw, "p_raw_share": p_raw,
                             "r_ilr": r_ilr, "p_ilr": p_ilr,
                             "method": method,
                             "pair_class": "pre-registered (plan s3)"})
            logger.info("stance group '%s': %d communities, ILR validation "
                        "pairs computed", gname, int(ok.sum()))

        # ---- binary share groups (two-part compositions, amendment e) --
        for bname, bcols in (rc.get("binary_share_groups", {}) or {}).items():
            for col in bcols:
                if col not in memo.columns:
                    logger.warning("[%s] binary share group '%s': column "
                                   "'%s' not in the memo table, skipped",
                                   variant, bname, col)
                    continue
                p = memo[col].astype(float).clip(0.0, 1.0)
                ok = p.notna()
                if not ok.any():
                    logger.warning("[%s] binary share group '%s': column "
                                   "'%s' has no usable rows, skipped",
                                   variant, bname, col)
                    continue
                two = np.column_stack([p[ok].to_numpy(),
                                        1.0 - p[ok].to_numpy()])
                Xr = replace_zeros(two, delta)
                ilr = ilr_helmert(Xr)
                memo_out.loc[ok, f"ilr_{col}"] = ilr[:, 0]
                d = memo.loc[ok, ["community_code", col]].merge(
                    master[["community_code", x_col]], on="community_code",
                    how="left")
                r_raw, p_raw = _corr(d[col].to_numpy(dtype=float),
                                     d[x_col].to_numpy(dtype=float), method)
                r_ilr, p_ilr = _corr(ilr[:, 0],
                                     d[x_col].to_numpy(dtype=float), method)
                rows.append({"variant": variant, "group": bname, "pair": col,
                             "ilr_definition": "logit(share) / sqrt(2) of the "
                             "two-part composition (share, 1 - share)",
                             "n": int(ok.sum()),
                             "r_raw_share": r_raw, "p_raw_share": p_raw,
                             "r_ilr": r_ilr, "p_ilr": p_ilr,
                             "method": method,
                             "pair_class": "exploratory (plan s2, amendment e)"})
                logger.info("[%s] binary share group '%s' column '%s': %d "
                            "communities, logit ILR companion computed",
                            variant, bname, col, int(ok.sum()))
        memo_out.to_csv(outdir / f"coda_memo_ilr_{variant}.csv", index=False)
    else:
        logger.warning("[%s] memo index table not found (%s) -> stance "
                       "composition ILR, binary share companions and the "
                       "pre-registered validation pairs skipped",
                       variant, memo_path)

    # ---- exploratory: master-group ILR coordinates vs x ----------------
    for gname in groups:
        ilr_cols = [c for c in out.columns
                    if c.startswith(f"ilr_{gname}_") and c in out.columns]
        for col in ilr_cols:
            d = out[["community_code", col]].merge(
                master[["community_code", x_col]], on="community_code",
                how="left")
            r_ilr, p_ilr = _corr(d[col].to_numpy(dtype=float),
                                 d[x_col].to_numpy(dtype=float), method)
            rows.append({"variant": variant, "group": gname, "pair": col,
                         "ilr_definition": f"Helmert ILR coordinate {col}",
                         "n": int(d[col].notna().sum()),
                         "r_raw_share": np.nan, "p_raw_share": np.nan,
                         "r_ilr": r_ilr, "p_ilr": p_ilr,
                         "method": method, "pair_class": "exploratory"})
    return rows


def main(configs):
    """Main (v1.2.0): run the CoDA layer for every variant in
    run_time_config.coverage_variants (default: coverage_variant alone),
    then write the stacked validation-pair table with BH adjustment WITHIN
    each variant (each variant's pair set is its own multiplicity
    family)."""
    logger.info("running main method...")
    rc = configs["run_time_config"]
    outdir = Path(configs["project_dir"] / configs["directories"]["output_subdir"])
    outdir.mkdir(parents=True, exist_ok=True)
    variants = rc.get("coverage_variants") or \
        [rc.get("coverage_variant", "conservative")]
    all_rows = []
    for i, variant in enumerate(variants):
        logger.info("coverage variant %s (%d/%d)", variant, i + 1,
                    len(variants))
        all_rows.extend(run_variant(variant, rc, configs, outdir))
    if all_rows:
        pairs = pd.DataFrame(all_rows)
        pairs["p_raw_share_bh"] = np.nan
        pairs["p_ilr_bh"] = np.nan
        for _v, g in pairs.groupby("variant"):
            both = pd.concat([g["p_raw_share"], g["p_ilr"]])
            adj = _bh(both.to_numpy())
            pairs.loc[g.index, "p_raw_share_bh"] = adj[:len(g)]
            pairs.loc[g.index, "p_ilr_bh"] = adj[len(g):]
        pairs.to_csv(outdir / "coda_validation_pairs.csv", index=False)
        logger.info("validation pairs: %d rows across %d variants (%d "
                    "pre-registered rows) -> %s", len(pairs),
                    pairs["variant"].nunique(),
                    int((pairs["pair_class"].str.startswith("pre-registered")).sum()),
                    outdir / "coda_validation_pairs.csv")
    logger.info("coda_transforms done -> %s", outdir)


if __name__ == "__main__":
    configs = load_and_validate_configs()
    main(configs)
    if _HAS_SRC:
        log_run_completion(configs["project_dir"], "coda_transforms",
                           Path(str(configs["specific_config_file"])).name)

#============================   End Of File   ================================
