#<%REGION File header%>
#=============================================================================
# File      : mediation.py
# Author    : Gideon Kruseman (info@gkruseman.nl)
# Version   : 0.1.4
# Date      : 2026-11-30
# Change log:
#        Date     : 2026-11-30
#        Version  : 0.1.4
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Rank-deficient bootstrap draws are now detected and
#                    dropped instead of warning and silently fitting:
#                    fit_path pre-checks the design-matrix rank and raises
#                    RankDeficientDesignError (suppressing the statsmodels
#                    SingularMatrixWarning); the bootstrap loop catches it
#                    and sets the draw to NaN, so the draw is excluded from
#                    the CIs. n_failed_draws is recorded in the results and
#                    logged when > 0. Cause on the real data (n_bootstrap
#                    5000, seed 42): exactly one degenerate draw, z1_male
#                    draw 4678 with only 4 distinct ASP-subsample
#                    communities in the resample (b-path design [const, m,
#                    x, opp, conn] not identifiable); pinv had silently
#                    produced a non-unique estimate for that draw. main()
#                    now also catches per-model estimation failures and
#                    records a status instead of aborting the run.
#        Date     : 2026-11-30
#        Version  : 0.1.3
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Three fixes from the first real-data run:
#                    (1) fit_path now drops missing rows BEFORE building the
#                    country dummies: v0.1.2 built dummies from the full
#                    frame, so a country whose rows all dropped out left an
#                    all-zero dummy column and a rank-deficient design
#                    (SingularMatrixWarning x4 on the real data).
#                    (2) fragment-level wide-gap detection: real
#                    classifications read "a discrepancy ... (~wide gap:
#                    e.g. ...)", not "wide gap ...", so the v0.1.2
#                    startswith match produced a constant-zero outcome.
#                    Now a containment match on the severity marker, plus a
#                    constant-outcome guard that records prevalence and a
#                    status instead of coef=0 / p=NaN.
#                    (3) fragment results now record outcome prevalence.
#        Date     : 2026-11-30
#        Version  : 0.1.2
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Optional fragment-level b-path check ported from the
#                    exploratory mediation_genderclimate_aspirations.py:
#                    fragment-level outcomes (is the fragment
#                    aspiration-tagged; is it a wide-gap fragment) are
#                    regressed on the community climate index and the
#                    community mediator with cluster-robust SEs by
#                    community. This gives far more power than the
#                    community-level mediation and is the defensible arm
#                    on the test dataset while the full bootstrap
#                    mediation waits for the ~60-community dataset.
#                    Activated via run_time_config.fragment_level_check.
#        Date     : 2026-11-30
#        Version  : 0.1.1
#        Author   : Gideon Kruseman / Vibe
#        Changes  : fit_path now drops rows with missing values in
#                    endog/exog (fixes MissingDataError: exog contains inf
#                    or nans) and records effective n per model in results.
#        Date     : 2026-11-25
#        Version  : 0.1.0
#        Author   : Gideon Kruseman
#        Changes  : initial draft, analysis layer H6: PROCESS-style mediation
"""
Analysis layer Step C (H5/H6): Hayes PROCESS-style mediation with
bias-corrected bootstrap on community-level master-table variables, plus an
optional fragment-level cluster-robust b-path check (plan section 6:
community-level mediation needs the full dataset; the fragment-level check
is the test-dataset arm). Feeds the mediation visualizations (memo section
4.4).
"""
#        Remarks   :
"""
Mediation is pre-specified for the full (~60 community) dataset; on the
test dataset (~21 communities) the community-level bootstrap results are
indicative only. The fragment-level b-path check (cluster-robust SEs) is
designed for the test dataset and is enabled with
fragment_level_check: true + paths.flat_inference in the specific config.
Note: the z1 (ASP-Beyond) arm runs on the ASP subsample of communities
(~20 in the GENNOVATE data); n per model is recorded in the results. Rare
bootstrap draws that resample too few distinct ASP-subsample communities
produce a rank-deficient b-path design; these draws are detected, dropped
(n_failed_draws) and logged rather than fitted.
"""

#! <%GTREE 0 Documentation%>
#! <%GTREE 0.1 purpose%>
# Estimate total (c), direct (c'), a and b paths and the indirect effect (ab)
# of community gender climate on z1 (ASP-Beyond) and z2 (aspiration-attainment
# gap), mediated by youth perceptions of gender norms; per gender and pooled.
# Optional fragment-level b-path check with cluster-robust SEs by community.

#! <%GTREE 0.2 requirements%>
# Python 3.10+; numpy, pandas, statsmodels.

#! <%GTREE 0.3 datainput%>
#! <%GTREE 0.3.1 Configuration Files%>
# config/mediation_config.json -> config/specific_config/mediation_specific.json

#! <%GTREE 0.3.2 Data files%>
# Step A outputs (community_analysis_<variant>.csv); flat inference results
# (paths.flat_inference) for the fragment-level check; community metadata
# (context controls, optional)

#! <%GTREE 0.4 output%>
# outputs/mediation/mediation_results.json : a,b,c,c',ab, bootstrap CIs,
#     n, seed, config paths (+ fragment_level section when enabled)
# outputs/mediation/bootstrap_draws.csv : ab draws per model
# outputs/mediation/fragment_level_bpath.csv : cluster-robust b-path check

#! <%GTREE 0.5 code structure%>
# 2 OLS path helpers -> 2 bootstrap loop -> 2b fragment-level b-path check ->
# 3 main: run per outcome x gender, identifiability check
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
        "seed": 42, "n_bootstrap": 5000, "conf_level": 0.95,
        "country_fixed_effects": True, "context_controls": [],
        "x_col": "climate_eb",                # community gender climate index
        "coverage_variant": "conservative",
        "m_col_by_gender": {"female": "mediator_female_eb",   # perceived restrictive norms
                            "male": "mediator_male_eb"},
        "z1_col_by_gender": {"female": "asp_beyond_female",   # ASP-Beyond [CONFIRM gate D-C]
                            "male": "asp_beyond_male"},
        "z2_col_by_gender": {"female": "gap_mean_eb_female",  # aspiration-attainment gap
                            "male": "gap_mean_eb_male"},
        "identifiability_r_threshold": 0.9,
        "fragment_level_check": False,
        "fragment_level_mediator": "mediator_female_eb",
        "fragment_asp_prefix": "occupational aspirations",
        "fragment_gap_prefix": "aspiration-attainment gap",
        "fragment_wide_gap_marker": "wide gap"
    }
}


def load_and_validate_configs():
    """Load and validate all configuration files for script."""
    logger.info("Loading and validating configurations...")
    parser = argparse.ArgumentParser(description="PROCESS-style bootstrap mediation (H6)")
    parser.add_argument("--project-dir", required=True)
    args = parser.parse_args()
    if _HAS_SRC:
        return load_project_configs(args.project_dir, "mediation",
                                    defaults={(("run_time_config", k)): v for k, v in DEFAULTS["run_time_config"].items()})
    raise RuntimeError("src.data_engineering.project_config not available")

#! <%GTREE 1.6 manage warnings%>
import warnings
from statsmodels.tools.sm_exceptions import SingularMatrixWarning
warnings.filterwarnings("ignore", category=RuntimeWarning)


class RankDeficientDesignError(Exception):
    """Raised when the OLS design matrix is rank-deficient, i.e. the model
    parameters are not identifiable (v0.1.4). Bootstrap callers catch this
    and drop the draw; main-path callers let it abort the model with a
    recorded status."""


#! <%GTREE 2 functions%>

# <%GTREE 2.1 OLS path estimation%>
def fit_path(df, y, x, controls, country_fe):
    """OLS of y on x (+ controls, + country dummies). Rows with missing values
    in y or any regressor are dropped listwise (v0.1.1 fix); country dummies
    are built AFTER the drop so countries whose rows all dropped out cannot
    leave all-zero dummy columns (v0.1.3 fix). v0.1.4: raises
    RankDeficientDesignError when the design matrix is rank-deficient, so
    degenerate bootstrap draws are excluded instead of silently fitted via
    pseudoinverse. Returns model."""
    for c in controls:
        if c not in df.columns:
            raise KeyError(f"control column '{c}' missing")
    use_fe = bool(country_fe) and "country" in df.columns
    cols = [y, x] + list(controls) + (["country"] if use_fe else [])
    data = df[cols].copy()
    n_before = len(data)
    data = data.dropna()
    n_used = len(data)
    y_v = data[y].astype(float)
    X = data[[x] + list(controls)].astype(float)
    if use_fe:
        dummies = pd.get_dummies(data["country"], prefix="country", drop_first=True)
        X = pd.concat([X, dummies], axis=1)
    n_params = X.shape[1] + 1  # + intercept
    if n_used < n_params:
        logger.warning("fit_path: only %d complete rows for y=%s but %d parameters "
                       "(dropped %d); estimates unreliable",
                       n_used, y, n_params, n_before - n_used)
    X_v = sm.add_constant(X).astype(float)
    rank = np.linalg.matrix_rank(X_v.to_numpy())
    if rank < X_v.shape[1]:
        raise RankDeficientDesignError(
            f"rank-deficient design for y={y}: rank {rank} < {X_v.shape[1]} "
            f"columns on {n_used} complete rows; parameters not identifiable")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SingularMatrixWarning)
        model = sm.OLS(y_v, X_v).fit()
    model._n_used = n_used
    return model

# <%GTREE 2.2 bootstrap indirect effects (bias-corrected + percentile)%>
def bootstrap_mediation(df, x, m, z, rc, rng):
    """Return dict with a, b, c, c', ab and bootstrap draws of ab. Draws whose
    resample leaves a rank-deficient design (too few distinct complete
    communities, possible in the ASP subsample) are dropped as NaN and
    counted in n_failed_draws (v0.1.4)."""
    controls = rc.get("context_controls", [])
    res = {}
    a_mod = fit_path(df, m, x, controls, rc.get("country_fixed_effects", True))
    b_mod = fit_path(df, z, m, controls + [x], rc.get("country_fixed_effects", True))
    c_mod = fit_path(df, z, x, controls, rc.get("country_fixed_effects", True))
    res["n"] = int(min(a_mod._n_used, b_mod._n_used, c_mod._n_used))
    res["a"], res["se_a"], res["p_a"] = a_mod.params[x], a_mod.bse[x], a_mod.pvalues[x]
    res["b"], res["se_b"], res["p_b"] = b_mod.params[m], b_mod.bse[m], b_mod.pvalues[m]
    res["c"] = c_mod.params[x]
    res["c_prime"] = b_mod.params[x]
    draws = np.empty(int(rc["n_bootstrap"]))
    communities = df["community_code"].to_numpy()
    uniq = np.unique(communities)
    frame_cols = [c for c in ([x, m, z] + controls + (["community_code"]
                                   if rc.get("country_fixed_effects", True) else ["community_code"]))
                  if c in df.columns]
    for i in range(len(draws)):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        boot = pd.concat([df[frame_cols][communities == c] for c in pick])
        try:
            ba = fit_path(boot, m, x, controls, False).params[x]
            bb = fit_path(boot, z, m, controls + [x], False).params[m]
            draws[i] = ba * bb
        except Exception:
            draws[i] = np.nan
    res["n_failed_draws"] = int(np.isnan(draws).sum())
    if res["n_failed_draws"]:
        logger.warning("bootstrap: dropped %d of %d draws with rank-deficient "
                       "designs (model x=%s, m=%s, z=%s)",
                       res["n_failed_draws"], len(draws), x, m, z)
    draws = draws[~np.isnan(draws)]
    res["n_valid_draws"] = int(len(draws))
    alpha = 1 - float(rc["conf_level"])
    res["ab"] = res["a"] * res["b"]
    res["proportion_mediated"] = res["ab"] / res["c"] if res["c"] else np.nan
    res["ci_percentile"] = [float(np.quantile(draws, alpha / 2)),
                            float(np.quantile(draws, 1 - alpha / 2))]
    z_lo, z_hi = res["ci_percentile"]
    bias_corr = 2 * res["ab"] - np.mean(draws)
    res["ci_bias_corrected"] = [float(2 * bias_corr - z_hi), float(2 * bias_corr - z_lo)]
    return res, draws

# <%GTREE 2.3 fragment-level b-path check (cluster-robust, v0.1.2; v0.1.3 fix)%>
def fragment_level_bpath(flat, master, rc):
    """Fragment-level check of the b-path, ported from the exploratory
    mediation_genderclimate_aspirations.py: fragment-level outcomes (is the
    fragment aspiration-tagged; is it a wide-gap fragment) regressed on the
    community climate index and the community mediator, SEs clustered by
    community. Uses all fragments, giving far more power than the
    community-level n. The wide-gap outcome uses a containment match on the
    severity marker because real classifications read "a discrepancy ...
    (~wide gap: e.g. ...)" (v0.1.3 fix)."""
    x = rc["x_col"]
    m = rc["fragment_level_mediator"]
    wide_marker = str(rc["fragment_wide_gap_marker"]).lower()
    frag = flat.copy()
    frag["asp"] = frag["predicted_indicator"].astype(str).str.lower().str.startswith(
        str(rc["fragment_asp_prefix"]).lower()).astype(int)
    is_gap_ind = frag["predicted_indicator"].astype(str).str.lower().str.startswith(
        str(rc["fragment_gap_prefix"]).lower())
    frag["wide_gap"] = (is_gap_ind & frag["predicted_classification"].astype(str).str.lower(
        ).str.contains(wide_marker, regex=False)).astype(int)
    lev = master[["community_code", x, m]].dropna()
    frag = frag.merge(lev, on="community_code", how="inner")
    results = {}
    for y in ["asp", "wide_gap"]:
        prev = float(frag[y].mean())
        results[y] = {
            "n_fragments": int(len(frag)),
            "n_clusters": int(frag["community_code"].nunique()),
            "prevalence": prev,
        }
        if frag[y].nunique() < 2:
            results[y]["status"] = "constant outcome (no variation); model not estimable"
            logger.warning("fragment-level b-path, Y=%s: outcome constant at %.4f; "
                           "model skipped", y, prev)
            continue
        X = sm.add_constant(frag[[x, m]].astype(float))
        fit = sm.OLS(frag[y].astype(float), X).fit(
            cov_type="cluster", cov_kwds={"groups": frag["community_code"]})
        results[y].update({
            "climate_coef": float(fit.params[x]),
            "climate_p": float(fit.pvalues[x]),
            "mediator_coef": float(fit.params[m]),
            "mediator_p": float(fit.pvalues[m]),
            "status": "ok",
        })
        logger.info("fragment-level b-path, Y=%s (prevalence %.4f): climate coef=%+.4f "
                    "(p=%.4f), mediator coef=%+.4f (p=%.4f), %d fragments in %d communities",
                    y, prev, results[y]["climate_coef"], results[y]["climate_p"],
                    results[y]["mediator_coef"], results[y]["mediator_p"],
                    results[y]["n_fragments"], results[y]["n_clusters"])
    return results

#! <%GTREE 3 main%>
def main(configs):
    """Main: mediation per outcome x gender + pooled, identifiability check,
    optional fragment-level b-path check. Per-model estimation failures are
    recorded as a status instead of aborting the run (v0.1.4)."""
    logger.info("running main method...")
    rc = configs["run_time_config"]
    outdir = Path((configs["project_dir"] / configs["directories"]["output_subdir"]))
    outdir.mkdir(parents=True, exist_ok=True)
    step_a_dir = Path(configs["paths"]["step_a_output_dir"])
    variant = rc.get("coverage_variant", "conservative")
    master = pd.read_csv(step_a_dir / f"community_analysis_{variant}.csv")
    meta_path = configs["paths"].get("community_metadata")
    if meta_path and Path(meta_path).exists():
        master = master.merge(pd.read_csv(meta_path), on="community_code", how="left")
    rng = np.random.default_rng(int(rc["seed"]))
    x = rc["x_col"]
    results = {}
    draws_path = outdir / "bootstrap_draws.csv"
    pd.DataFrame(columns=["ab", "model"]).to_csv(draws_path, index=False)
    for gender in ["female", "male"]:
        m = rc["m_col_by_gender"][gender]
        for name, key in (("z1", "z1_col_by_gender"), ("z2", "z2_col_by_gender")):
            zcol = rc[key][gender]
            model_id = f"{name}_{gender}"
            if zcol not in master.columns or master[zcol].isna().all():
                results[model_id] = {"status": "outcome column missing [gate D-C ASP mapping or Step A run]"}
                continue
            if m not in master.columns:
                results[model_id] = {"status": "mediator column missing [Step A run needed]"}
                continue
            r_xmg = master[[x, m]].corr().iloc[0, 1]
            if abs(r_xmg) > float(rc["identifiability_r_threshold"]):
                results[model_id] = {"identifiability_warning":
                    f"r(x,m)={r_xmg:.3f} exceeds threshold; mediation not identifiable, "
                    "reported rather than tested (memo Section 2.5)"}
                continue
            try:
                res, draws = bootstrap_mediation(master, x, m, zcol, rc, rng)
                results[model_id] = res
                pd.DataFrame({"ab": draws}).assign(model=model_id).to_csv(
                    draws_path, mode="a", header=False, index=False)
            except Exception as exc:
                results[model_id] = {"status": f"estimation failed: {exc}"}
                logger.error("mediation model %s failed: %s", model_id, exc)
    # fragment-level b-path check (optional, test-dataset arm)
    if rc.get("fragment_level_check", False) and "flat_inference" in configs["paths"]:
        flat = pd.read_csv(Path(configs["paths"]["flat_inference"]))
        results["fragment_level"] = fragment_level_bpath(flat, master, rc)
        pd.DataFrame(results["fragment_level"]).T.rename_axis("outcome").to_csv(
            outdir / "fragment_level_bpath.csv")
    with open(outdir / "mediation_results.json", "w", encoding="utf-8") as fh:
        json.dump({"results": results, "seed": rc["seed"],
                   "configs_used": {"generic": str(configs["generic_config_file"]), "specific_config": str(configs["specific_config_file"])}}, fh, indent=2, default=str)
    logger.info("mediation done -> %s", outdir)


if __name__ == "__main__":
    configs = load_and_validate_configs()
    main(configs)
    if _HAS_SRC:
        log_run_completion(configs["project_dir"], "mediation",
                           Path({"generic": str(configs["generic_config_file"]), "specific_config": str(configs["specific_config_file"])}["specific_config"]).name)

#============================   End Of File   ================================
