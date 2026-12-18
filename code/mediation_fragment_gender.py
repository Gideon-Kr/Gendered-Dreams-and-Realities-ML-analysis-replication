#<%REGION File header%>
#=============================================================================
# File      : mediation_fragment_gender.py
# Author    : Gideon Kruseman (info@gkruseman.nl)
# Version   : 0.1.0
# Date      : 2026-12-10
# Change log:
#        Date     : 2026-12-10
#        Version  : 0.1.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Initial version. Gender-disaggregated replication and
#                    extension of the mediation.py fragment-level b-path arm
#                    (H6), per Gideon's 2026-12-10 brief. The memo's
#                    fragment-level mediation statistic pools respondent
#                    genders; every fragment carries respondent gender in its
#                    metadata (gender field, also encoded in the provenance
#                    suffix, e.g. BD3E_F), so the fix splits on it. Three
#                    deliverables, in the order of the brief:
#                    (1) gender coverage audit of the analysis input BEFORE
#                        any stratified run (documented, never silent): raw
#                        value counts, provenance-suffix cross-check, per
#                        community x gender fragment counts, support-floor
#                        flags, balanced-community list;
#                    (2) gender-stratified fragment-level b-path: the same
#                        cluster-robust statistic as mediation.py v0.1.4,
#                        computed per stratum (pooled / female / male), on
#                        the full analysis base AND on the balanced subset of
#                        communities where both gender strata clear the
#                        support floor (thin-cell caution), with story-change
#                        summaries of each stratum against pooled;
#                    (3) pooled gender-interaction model: the fragment-level
#                        outcome regressed on climate, mediator, a male
#                        dummy and the two interactions climate x male and
#                        mediator x male (the direct "does the effect differ
#                        by respondent gender" test), plus a joint Wald test
#                        on the two interaction terms.
#                    Pooled results must replicate mediation.py exactly; a
#                    built-in replication check against
#                    outputs/mediation/fragment_level_bpath.csv is written
#                    into the results json and any mismatch is logged as a
#                    status. New files only: mediation.py v0.1.4 and the
#                    existing outputs/mediation/ files are not touched.
#        Remarks   :
"""
Design decisions (Gideon's brief, 2026-12-10):
- The community mediator stays the configured women's EB mediator
  (mediator_female_eb) for ALL strata by default, so stratum coefficients are
  comparable against the memo's published pooled result; a per-stratum
  override (fragment_level_mediator_by_stratum, e.g. {"male":
  "mediator_male_eb"}) is supported and its use is recorded in the results.
- Fragments whose gender field does not normalize to female/male are counted
  as "unassigned" by the audit, kept in the pooled stratum (replication
  requires it) and excluded from the female/male strata and from the
  interaction model; nothing is silently dropped.
- The provenance suffix (_F/_M) is used as a cross-check of the gender field,
  not as a replacement: use_provenance_gender_fallback (default False) can
  fill unassigned genders from the suffix, and the audit reports how many
  rows that would change.
- Thin cells are flagged, not shrunk: the support floor
  (fragment_support_floor, default 5) marks community x gender cells below
  the floor, and the balanced-sample run repeats the stratified statistic on
  communities where both strata clear the floor. The community mediator
  itself is already EB-shrunk by Step A, so no new shrinkage is introduced.
- No multiplicity control: this is an exploratory amendment arm; all p-values
  are nominal and reported as such (the mediation family already carries no
  FDR control in the memo's multiplicity map).
"""
#! <%GTREE 0 Documentation%>
#! <%GTREE 0.1 purpose%>
# Gender-disaggregated fragment-level b-path check (H6): (1) coverage audit of
# respondent gender in the fragment-level analysis base, (2) the mediation.py
# fragment-level statistic re-estimated per respondent-gender stratum
# (pooled / female / male; full base and floor-balanced communities), with a
# pooled replication check against the published arm, and (3) a pooled
# gender-interaction model (climate x male, mediator x male) with a joint Wald
# test. Answers: does the fragment-level H6 signal (and the pooled result it
# was previously reported on) change when respondent gender is separated out.

#! <%GTREE 0.2 requirements%>
# Python 3.10+; numpy, pandas, statsmodels.

#! <%GTREE 0.3 datainput%>
#! <%GTREE 0.3.1 Configuration Files%>
# config/mediation_fragment_gender_config.json ->
#     config/specific_config/mediation_fragment_gender_specific.json

#! <%GTREE 0.3.2 Data files%>
# Flat inference results (paths.flat_inference; the same file the mediation
# fragment arm uses, gender + provenance columns included). Step A community
# table (outputs/master_table/community_analysis_<variant>.csv) for the
# climate index and the EB mediator(s). Optional pooled reference
# (paths.pooled_reference, default outputs/mediation/fragment_level_bpath.csv)
# for the replication check.

#! <%GTREE 0.4 output%>
# outputs/mediation_fragment_gender/gender_coverage_audit.csv :
#     per community x gender fragment counts + support-floor flags
# outputs/mediation_fragment_gender/fragment_level_bpath_by_gender.csv :
#     stratified b-path results (sample x stratum x outcome)
# outputs/mediation_fragment_gender/fragment_level_bpath_gender_interaction.csv :
#     interaction-model results (outcome x coefficient)
# outputs/mediation_fragment_gender/mediation_fragment_gender_results.json :
#     full results incl. raw-level coverage audit, replication check,
#     statuses, seed, config paths

#! <%GTREE 0.5 code structure%>
# 2.1 build_fragment_frame (replicates the mediation.py fragment arm exactly)
# -> 2.2 pooled replication check -> 2.3 gender coverage audit (two levels)
# -> 2.4 stratified b-path (strata x outcomes x samples, story summaries)
# -> 2.5 gender interaction model (joint Wald) -> 3 main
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
        "coverage_variant": "conservative",
        "x_col": "lopez_gender_climate",           # community gender climate (official score)
        "fragment_level_mediator": "mediator_female_eb",  # women's EB mediator (memo arm)
        "fragment_asp_prefix": "occupational aspirations",
        "fragment_gap_prefix": "aspiration-attainment gap",
        "fragment_wide_gap_marker": "wide gap",
        "gender_col": "gender",
        "provenance_col": "provenance",
        "gender_value_map": {"female": "female", "f": "female",
                             "male": "male", "m": "male"},
        "fragment_support_floor": 5,                # min fragments per community x gender
        "fragment_level_mediator_by_stratum": {},   # e.g. {"male": "mediator_male_eb"}
        "use_provenance_gender_fallback": False,    # fill unassigned gender from _F/_M
        "min_clusters": 10                          # min communities to estimate a stratum
    }
}


def load_and_validate_configs():
    """Load and validate all configuration files for script."""
    logger.info("Loading and validating configurations...")
    parser = argparse.ArgumentParser(
        description="Gender-disaggregated fragment-level b-path check (H6)")
    parser.add_argument("--project-dir", required=True)
    args = parser.parse_args()
    if _HAS_SRC:
        return load_project_configs(
            args.project_dir, "mediation_fragment_gender",
            defaults={(("run_time_config", k)): v
                       for k, v in DEFAULTS["run_time_config"].items()})
    raise RuntimeError("src.data_engineering.project_config not available")

#! <%GTREE 1.6 manage warnings%>
import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning)

#! <%GTREE 2 functions%>

# <%GTREE 2.1 build fragment frame (exact replication of the mediation.py arm)%>
def build_fragment_frame(flat, master, rc):
    """Replicate the mediation.py fragment-level arm frame EXACTLY (v0.1.4
    logic, no gender filtering), then add normalized respondent gender and
    the provenance suffix. Pooled rows must match
    outputs/mediation/fragment_level_bpath.csv (n 4268 / 55 clusters on the
    real conservative data); the check runs in main().

    gender_norm: gender field normalized via gender_value_map; anything else
    (including empty/NaN) -> "unassigned".
    prov_suffix: provenance tail "_F"/"_M" -> "F"/"M", else "other"."""
    x = rc["x_col"]
    m = rc["fragment_level_mediator"]
    wide_marker = str(rc["fragment_wide_gap_marker"]).lower()
    gcol = rc["gender_col"]
    pcol = rc["provenance_col"]
    frag = flat.copy()
    frag["asp"] = frag["predicted_indicator"].astype(str).str.lower().str.startswith(
        str(rc["fragment_asp_prefix"]).lower()).astype(int)
    is_gap_ind = frag["predicted_indicator"].astype(str).str.lower().str.startswith(
        str(rc["fragment_gap_prefix"]).lower())
    frag["wide_gap"] = (is_gap_ind & frag["predicted_classification"].astype(
        str).str.lower().str.contains(wide_marker, regex=False)).astype(int)
    # exact mediation.py merge: dropna on [community_code, x, m], inner join
    lev = master[["community_code", x, m]].dropna()
    frag = frag.merge(lev, on="community_code", how="inner")
    # normalized gender + provenance suffix
    gmap = {str(k).strip().lower(): str(v) for k, v in rc["gender_value_map"].items()}
    gnorm = frag[gcol].astype(str).str.strip().str.lower().map(gmap)
    frag["gender_norm"] = gnorm.fillna("unassigned")
    prov = frag[pcol].astype(str).str.strip().str.upper()
    frag["prov_suffix"] = np.where(prov.str.endswith("_F"), "F",
                          np.where(prov.str.endswith("_M"), "M", "other"))
    if bool(rc.get("use_provenance_gender_fallback", False)):
        fill = (frag["gender_norm"] == "unassigned") & frag["prov_suffix"].isin(["F", "M"])
        frag.loc[fill & (frag["prov_suffix"] == "F"), "gender_norm"] = "female"
        frag.loc[fill & (frag["prov_suffix"] == "M"), "gender_norm"] = "male"
        frag["gender_filled_from_provenance"] = fill.astype(int)
    else:
        frag["gender_filled_from_provenance"] = 0
    return frag


# <%GTREE 2.2 pooled replication check against the published arm%>
def pooled_replication_check(frag, rc, reference_csv):
    """Re-estimate the pooled statistic in-sample and compare with the
    published fragment_level_bpath.csv (mediation.py output). Mismatches are
    returned as statuses, never raised: this is a verification record."""
    out = {"reference_file": str(reference_csv),
           "reference_exists": bool(reference_csv.exists())}
    pooled = estimate_bpath(frag, rc, rc["fragment_level_mediator"],
                            strata_mask=None, y_cols=["asp", "wide_gap"])
    out["recomputed_pooled"] = {y: pooled[y] for y in ["asp", "wide_gap"]}
    if reference_csv.exists():
        ref = pd.read_csv(reference_csv).set_index("outcome")
        for y in ["asp", "wide_gap"]:
            checks = {}
            for key, refcol in (("n_fragments", "n_fragments"),
                                ("n_clusters", "n_clusters"),
                                ("climate_coef", "climate_coef"),
                                ("mediator_coef", "mediator_coef"),
                                ("climate_p", "climate_p"),
                                ("mediator_p", "mediator_p")):
                if y in ref.index and refcol in ref.columns:
                    got = float(pooled[y].get(key, float("nan")))
                    want = float(ref.loc[y, refcol])
                    ok = (abs(got - want) <= 1e-9 + 1e-9 * abs(want))
                    checks[refcol] = {"recomputed": got, "reference": want,
                                      "match": bool(ok)}
            verdict = all(c["match"] for c in checks.values()) if checks else None
            out[f"replication_{y}"] = {"checks": checks, "match": verdict}
            if verdict is False:
                logger.warning("replication check FAILED for outcome %s "
                               "(pooled frame differs from the published arm)", y)
            else:
                logger.info("replication check %s for outcome %s",
                            "passed" if verdict else "not available", y)
    return out


# <%GTREE 2.3 gender coverage audit (raw level + analysis-base level)%>
def audit_gender_coverage(flat, frag, rc, outdir):
    """Coverage audit BEFORE any stratified run (Gideon's caution 2): the
    split must be documented, never silent.

    Level 1 (raw file): value counts of the raw gender field, provenance
    suffix counts, gender x suffix cross-tab, disagreement counts, and how
    many unassigned rows the provenance fallback would recover.
    Level 2 (analysis base): per community x gender fragment counts,
    support-floor flags, communities missing a stratum, and the balanced
    community list (both strata >= floor) used by the balanced-sample run."""
    gcol = rc["gender_col"]
    pcol = rc["provenance_col"]
    floor = int(rc["fragment_support_floor"])
    audit = {}
    # level 1: raw file
    raw_g = flat[gcol].astype(str).str.strip().str.lower()
    raw_p = flat[pcol].astype(str).str.strip().str.upper()
    raw_sfx = np.where(raw_p.str.endswith("_F"), "F",
             np.where(raw_p.str.endswith("_M"), "M", "other"))
    audit["raw_file"] = {
        "n_rows": int(len(flat)),
        "gender_value_counts": {str(k): int(v) for k, v in raw_g.value_counts(dropna=False).items()},
        "provenance_suffix_counts": {str(k): int(v) for k, v in pd.Series(raw_sfx).value_counts().items()},
    }
    ct = pd.crosstab(raw_g, pd.Series(raw_sfx, name="prov_suffix"))
    audit["raw_file"]["gender_by_suffix_crosstab"] = {
        str(g): {str(s): int(ct.loc[g, s]) for s in ct.columns} for g in ct.index}
    assigned = raw_g.isin(["female", "male"])
    sfx_assigned = pd.Series(raw_sfx, index=flat.index).isin(["F", "M"])
    gnum = raw_g.map({"female": "F", "male": "M"})
    disagree = assigned & sfx_assigned & (gnum != pd.Series(raw_sfx, index=flat.index))
    recoverable = (~assigned) & sfx_assigned
    audit["raw_file"]["gender_vs_suffix_disagreements"] = int(disagree.sum())
    audit["raw_file"]["unassigned_but_suffix_recoverable"] = int(recoverable.sum())
    if disagree.sum() > 0:
        idx = flat.index[disagree][:20]
        audit["raw_file"]["disagreement_examples"] = [
            {"community_code": str(r.get("community_code")), "provenance": str(r.get(pcol)),
             "gender": str(r.get(gcol))} for _, r in flat.loc[idx].iterrows()]
    # level 2: analysis base
    per = frag.groupby(["community_code", "gender_norm"]).size().unstack(fill_value=0)
    for c in ["female", "male", "unassigned"]:
        if c not in per.columns:
            per[c] = 0
    per["n_total"] = per[["female", "male", "unassigned"]].sum(axis=1)
    per["female_below_floor"] = (per["female"] < floor).astype(int)
    per["male_below_floor"] = (per["male"] < floor).astype(int)
    per["balanced"] = ((per["female"] >= floor) & (per["male"] >= floor)).astype(int)
    per = per.reset_index()
    per.to_csv(outdir / "gender_coverage_audit.csv", index=False)
    audit["analysis_base"] = {
        "n_fragments": int(len(frag)),
        "n_communities": int(frag["community_code"].nunique()),
        "gender_norm_counts": {str(k): int(v) for k, v in frag["gender_norm"].value_counts().items()},
        "support_floor": floor,
        "communities_missing_female_stratum": int((per["female"] == 0).sum()),
        "communities_missing_male_stratum": int((per["male"] == 0).sum()),
        "communities_female_below_floor": int(per["female_below_floor"].sum()),
        "communities_male_below_floor": int(per["male_below_floor"].sum()),
        "n_balanced_communities": int(per["balanced"].sum()),
        "balanced_community_codes": sorted(per.loc[per["balanced"] == 1, "community_code"].astype(str).tolist()),
        "median_fragments_per_community": {s: float(frag[frag["gender_norm"] == s].groupby(
            "community_code").size().median()) if (frag["gender_norm"] == s).any() else None
            for s in ["female", "male"]},
        "gender_filled_from_provenance": int(frag["gender_filled_from_provenance"].sum()),
    }
    logger.info("coverage audit: base %d fragments in %d communities; female %s, "
                "male %s, unassigned %s; %d balanced communities (floor %d)",
                audit["analysis_base"]["n_fragments"],
                audit["analysis_base"]["n_communities"],
                audit["analysis_base"]["gender_norm_counts"].get("female", 0),
                audit["analysis_base"]["gender_norm_counts"].get("male", 0),
                audit["analysis_base"]["gender_norm_counts"].get("unassigned", 0),
                audit["analysis_base"]["n_balanced_communities"], floor)
    return per, audit


# <%GTREE 2.4 stratified fragment-level b-path (cluster-robust OLS)%>
def estimate_bpath(frame, rc, mediator, strata_mask, y_cols):
    """The mediation.py fragment-level statistic on (a subset of) the frame:
    OLS of the fragment outcome on [const, climate, mediator], cluster-robust
    SEs by community. strata_mask selects the stratum (None = pooled).
    A stratum-specific mediator column is merged from the master table by
    the caller before this call (see stratified_bpath)."""
    x = rc["x_col"]
    res = {}
    sub = frame if strata_mask is None else frame[strata_mask]
    for y in y_cols:
        d = sub[[y, x, mediator, "community_code"]].dropna()
        r = {"n_fragments": int(len(d)),
             "n_clusters": int(d["community_code"].nunique()),
             "prevalence": float(d[y].mean()) if len(d) else float("nan")}
        if len(d) == 0:
            r["status"] = "empty stratum; model not estimable"
            res[y] = r
            continue
        if d[y].nunique() < 2:
            r["status"] = "constant outcome (no variation); model not estimable"
            res[y] = r
            continue
        if d["community_code"].nunique() < int(rc["min_clusters"]):
            r["status"] = (f"too few clusters ({d['community_code'].nunique()}) "
                           f"below min_clusters {int(rc['min_clusters'])}); not estimated")
            res[y] = r
            continue
        X = sm.add_constant(d[[x, mediator]].astype(float))
        fit = sm.OLS(d[y].astype(float), X).fit(
            cov_type="cluster", cov_kwds={"groups": d["community_code"]})
        r.update({"climate_coef": float(fit.params[x]),
                  "climate_p": float(fit.pvalues[x]),
                  "mediator_coef": float(fit.params[mediator]),
                  "mediator_p": float(fit.pvalues[mediator]),
                  "mediator_used": mediator,
                  "status": "ok"})
        res[y] = r
    return res


def summarize_story_change(stratum_res, pooled_res):
    """Story-change summary of a stratum against pooled (mechanics only):
    sign agreement of both coefficients, and significance crossings at the
    nominal 0.05 bar. 'story_changed' is True if a coefficient sign flips or
    a p-value crosses 0.05 in either direction on either path."""
    out = {}
    for y in ["asp", "wide_gap"]:
        s, p = stratum_res.get(y, {}), pooled_res.get(y, {})
        if s.get("status") != "ok" or p.get("status") != "ok":
            out[y] = {"status": "not comparable (a side not estimable)"}
            continue
        d = {}
        for path in ["climate", "mediator"]:
            sc, pc = float(s[f"{path}_coef"]), float(p[f"{path}_coef"])
            sp, pp = float(s[f"{path}_p"]), float(p[f"{path}_p"])
            d[f"{path}_sign_agrees"] = bool(np.sign(sc) == np.sign(pc))
            before = pp < 0.05
            after = sp < 0.05
            d[f"{path}_sig_change"] = ("stays significant" if before and after else
                                       "loses significance" if before else
                                       "gains significance" if after else
                                       "stays non-significant")
        d["story_changed"] = bool(
            (not d["climate_sign_agrees"]) or (not d["mediator_sign_agrees"]) or
            d["climate_sig_change"] in ("loses significance", "gains significance") or
            d["mediator_sig_change"] in ("loses significance", "gains significance"))
        out[y] = d
    return out


def stratified_bpath(frag, master, rc, per, sample_label, balanced_codes):
    """Stratified arm on one sample ('all' or 'balanced'): pooled / female /
    male strata x outcomes, plus story-change summaries against pooled.
    Per-stratum mediator override is merged from the master table and its
    n effect is documented per row (mediator_used)."""
    x = rc["x_col"]
    base_m = rc["fragment_level_mediator"]
    overrides = {str(k): str(v) for k, v in
                 rc.get("fragment_level_mediator_by_stratum", {}).items()}
    frame = frag if sample_label == "all" else frag[
        frag["community_code"].astype(str).isin(balanced_codes)]
    rows = {}
    pooled = estimate_bpath(frame, rc, base_m, None, ["asp", "wide_gap"])
    rows["pooled"] = pooled
    for stratum in ["female", "male"]:
        mask = frame["gender_norm"] == stratum
        med = overrides.get(stratum, base_m)
        sub = frame
        if med != base_m:
            extra = master[["community_code", med]].dropna()
            sub = frame.merge(extra, on="community_code", how="inner")
            mask = (sub["gender_norm"] == stratum)
        rows[stratum] = estimate_bpath(sub, rc, med, mask, ["asp", "wide_gap"])
    stories = {stratum: summarize_story_change(rows[stratum], rows["pooled"])
               for stratum in ["female", "male"]}
    return {"estimates": rows, "story_vs_pooled": stories,
            "n_sample_fragments": int(len(frame)),
            "n_sample_communities": int(frame["community_code"].nunique())}


# <%GTREE 2.5 pooled gender-interaction model%>
def gender_interaction_bpath(frag, rc):
    """Pooled interaction arm (Gideon's option 2): fragment outcome on
    [const, climate, mediator, male, climate x male, mediator x male],
    cluster-robust SEs by community, on assigned-gender fragments only
    (unassigned rows are documented by the audit and excluded here).
    The interaction coefficients are the direct 'does the path differ by
    respondent gender' tests; the joint Wald test (chi2) covers both."""
    x = rc["x_col"]
    m = rc["fragment_level_mediator"]
    d = frag[frag["gender_norm"].isin(["female", "male"])].copy()
    d["male"] = (d["gender_norm"] == "male").astype(float)
    d[f"{x}__x__male"] = d[x].astype(float) * d["male"]
    d[f"{m}__x__male"] = d[m].astype(float) * d["male"]
    res = {"n_fragments": int(len(d)),
           "n_unassigned_excluded": int((frag["gender_norm"] == "unassigned").sum()),
           "n_clusters": int(d["community_code"].nunique()),
           "n_female": int((d["male"] == 0).sum()),
           "n_male": int((d["male"] == 1).sum())}
    for y in ["asp", "wide_gap"]:
        dy = d[[y, x, m, "male", f"{x}__x__male", f"{m}__x__male",
                "community_code"]].dropna()
        r = {"n_fragments": int(len(dy)),
             "prevalence": float(dy[y].mean()) if len(dy) else float("nan")}
        if len(dy) == 0 or dy[y].nunique() < 2:
            r["status"] = "constant or empty outcome; model not estimable"
            res[y] = r
            continue
        if dy["community_code"].nunique() < int(rc["min_clusters"]):
            r["status"] = "too few clusters; not estimated"
            res[y] = r
            continue
        X = sm.add_constant(dy[[x, m, "male", f"{x}__x__male", f"{m}__x__male"]].astype(float))
        fit = sm.OLS(dy[y].astype(float), X).fit(
            cov_type="cluster", cov_kwds={"groups": dy["community_code"]})
        names = list(fit.params.index)
        r.update({f"{p}_coef": float(fit.params[p]) for p in
                  [x, m, "male", f"{x}__x__male", f"{m}__x__male"]})
        r.update({f"{p}_p": float(fit.pvalues[p]) for p in
                  [x, m, "male", f"{x}__x__male", f"{m}__x__male"]})
        # joint Wald test on the two interaction terms (cluster-robust chi2)
        R = np.zeros((2, len(names)))
        for i, p in enumerate([f"{x}__x__male", f"{m}__x__male"]):
            R[i, names.index(p)] = 1.0
        wald = fit.wald_test(R, scalar=True)
        r["joint_interaction_wald_p"] = float(np.asarray(wald.pvalue).item())
        r["status"] = "ok"
        res[y] = r
        logger.info("interaction model Y=%s: climate x male p=%.4f, mediator x male "
                    "p=%.4f, joint Wald p=%.4f (n=%d fragments, %d clusters)",
                    y, r[f"{x}__x__male_p"], r[f"{m}__x__male_p"],
                    r["joint_interaction_wald_p"], len(dy),
                    dy["community_code"].nunique())
    return res


#! <%GTREE 3 main%>
def main(configs):
    """Main: build the fragment frame (exact replication of the mediation.py
    arm), run the replication check, the coverage audit, the stratified arm
    on both samples, and the interaction model; write all outputs."""
    logger.info("running main method...")
    rc = configs["run_time_config"]
    outdir = Path((configs["project_dir"] / configs["directories"]["output_subdir"]))
    outdir.mkdir(parents=True, exist_ok=True)
    step_a_dir = Path(configs["paths"]["step_a_output_dir"])
    variant = rc.get("coverage_variant", "conservative")
    master = pd.read_csv(step_a_dir / f"community_analysis_{variant}.csv")
    flat = pd.read_csv(Path(configs["paths"]["flat_inference"]))
    # 1. frame + replication check
    frag = build_fragment_frame(flat, master, rc)
    ref = configs["paths"].get(
        "pooled_reference", "outputs/mediation/fragment_level_bpath.csv")
    replication = pooled_replication_check(frag, rc,
                                           configs["project_dir"] / ref)
    # 2. coverage audit
    per, audit = audit_gender_coverage(flat, frag, rc, outdir)
    # 3. stratified arm: full base + floor-balanced communities
    balanced_codes = audit["analysis_base"]["balanced_community_codes"]
    strat_all = stratified_bpath(frag, master, rc, per, "all", balanced_codes)
    strat_bal = stratified_bpath(frag, master, rc, per, "balanced", balanced_codes)
    # 4. interaction arm
    interaction = gender_interaction_bpath(frag, rc)
    # 5. outputs
    rows = []
    for sample, block in (("all", strat_all), ("balanced", strat_bal)):
        for stratum in ["pooled", "female", "male"]:
            for y in ["asp", "wide_gap"]:
                r = dict(block["estimates"][stratum].get(y, {}))
                r.update({"sample": sample, "stratum": stratum, "outcome": y,
                          "n_sample_fragments": block["n_sample_fragments"],
                          "n_sample_communities": block["n_sample_communities"]})
                if stratum in block["story_vs_pooled"]:
                    story = block["story_vs_pooled"][stratum].get(y, {})
                    r["story_vs_pooled"] = json.dumps(story)
                rows.append(r)
    pd.DataFrame(rows).to_csv(outdir / "fragment_level_bpath_by_gender.csv", index=False)
    irows = []
    for y in ["asp", "wide_gap"]:
        r = dict(interaction.get(y, {}))
        r["outcome"] = y
        irows.append(r)
    pd.DataFrame(irows).to_csv(outdir / "fragment_level_bpath_gender_interaction.csv",
                               index=False)
    results = {"gender_coverage_audit": audit,
               "pooled_replication_check": replication,
               "stratified_bpath": {"all": strat_all, "balanced": strat_bal},
               "gender_interaction": interaction,
               "mediator_by_stratum_overrides": rc.get(
                   "fragment_level_mediator_by_stratum", {}),
               "use_provenance_gender_fallback": rc.get(
                   "use_provenance_gender_fallback", False),
               "note": "exploratory amendment arm; nominal p-values, no "
                       "multiplicity control (mediation family carries none "
                       "in the memo's multiplicity map)"}
    with open(outdir / "mediation_fragment_gender_results.json", "w",
              encoding="utf-8") as fh:
        json.dump({"results": results,
                   "configs_used": {"generic": str(configs["generic_config_file"]),
                                    "specific_config": str(configs["specific_config_file"])}},
                  fh, indent=2, default=str)
    logger.info("mediation_fragment_gender done -> %s", outdir)


if __name__ == "__main__":
    configs = load_and_validate_configs()
    main(configs)
    if _HAS_SRC:
        log_run_completion(configs["project_dir"], "mediation_fragment_gender",
                           Path(configs["specific_config_file"]).name)

#============================   End Of File   ================================
