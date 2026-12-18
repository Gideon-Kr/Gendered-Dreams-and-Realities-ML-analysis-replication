#<%REGION File header%>
#=============================================================================
# File      : build_memo_indices.py
# Author    : Gideon Kruseman (info@gkruseman.nl)
# Version   : 1.4.1
# Date      : 2026-12-02
# Change log:
#        Date     : 2026-12-02
#        Version  : 1.4.1
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Aspiration-share EB weight fix (user decision,
#                    quantified review 2026-12-02):
#                    shrunk_aspiration_share now shrinks on its OWN
#                    denominator mass (weight_col="total_soft") instead
#                    of the eb_shrink_share default n_soft (norm-stance
#                    mass). v1.4.0 moved the four conditional constructs
#                    onto their own soft denominators but left the
#                    aspiration share on the n_soft default, so a
#                    community's aspiration index was trusted in
#                    proportion to its NORM evidence while the share is
#                    estimated from ALL fragment mass
#                    (aspiration_soft / total_soft; note n_soft sums
#                    classification_probability over stance-classified
#                    norm fragments, total_soft sums
#                    indicator_probability over all fragments, so the
#                    two masses are not nested). With this change every
#                    shrunk construct uses its own denominator.
#                    Verified impact (both variants recomputed from
#                    fragment_scores_conservative.csv against the
#                    current master table, exact match): index values
#                    move little (pooled mean |diff| 0.004, max 0.017,
#                    5 of 60 communities > 0.01; per-gender max |diff|
#                    0.011 female / 0.004 male); mean trust weight
#                    rises 0.535 -> 0.635. Downstream:
#                    P1_aspiration_share paired Wilcoxon p 0.0432 ->
#                    0.0599 (crosses 0.05; the floor-5 sensitivity was
#                    already ns p=0.0797); H6 aspiration gender
#                    difference vs climate stays null (rho -0.060 ->
#                    -0.026); official validation climate vs pooled
#                    aspiration share strengthens (Spearman -0.363 ->
#                    -0.393, p 0.0047 -> 0.0021), climate vs male share
#                    unchanged (+0.5445), connectivity vs pooled
#                    p 0.039 -> 0.066, opportunity vs female p 0.020 ->
#                    0.040; mediation (fig 09), H1 (asp_beyond) and H7
#                    (ILR) unaffected (different input tables).
#        Date     : 2026-11-30
#        Version  : 1.4.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Expert-methods adoption (analysis plan v2.0.4,
#                    amendment e, from the domain experts' methods
#                    document methods_of_analysis_nov26_SH.md; recorded
#                    before reading the fresh rerun results): four new
#                    memo index families, pooled + per gender + female-
#                    minus-male gender-difference columns, all EB-shrunk
#                    within country x gender like the existing indices:
#                    (a) norm_prevalence = probability-weighted share of
#                    stance-classified norm fragments indicating the norm
#                    is PRESENT (confirming + nuancing; nuance counts
#                    FULLY here, a different convention from the stance
#                    shares' nuancing_weight 0.5, recorded in the plan
#                    amendment); (b) norm_rigidity = confirming share
#                    among present fragments (the {confirming, nuancing}
#                    conditional subcomposition); (c) gap_prevalence =
#                    wide + small share among gap-classified fragments;
#                    (d) gap_intensity = wide share among fragments
#                    expressing a gap. Rigidity and intensity are
#                    conditional constructs with small denominators: NaN
#                    when the present-fragment count <
#                    conditional_min_support (default 2, pooled AND per
#                    gender); the review table gains n_norm_present /
#                    n_gap_present with norm/gap_present_floor_met flags.
#                    Per-gender family floors apply as before
#                    (prevalence/rigidity gated with the norm family,
#                    gap prevalence/intensity with the gap family).
#                    typology_ml's gender feature frames exclude the new
#                    per-gender columns via its specific config (the
#                    16-feature pre-registration is unchanged);
#                    coda_transforms v1.2.0 computes the two-part logit
#                    companions as the CoDA sensitivity.
#        Date     : 2026-11-30
#        Version  : 1.3.1
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Support-floor sensitivity variants (RQ4 robustness,
#                    user request "run on the more conservative floor 5
#                    indices and compare"): the per-gender support floor
#                    (minimum_gender_support, default 3, exploratory) is
#                    now a parameter, and run_time_config.additional_
#                    support_floors (default []) lists extra floors that
#                    each emit a second pair of memo tables with a
#                    _floor<n> filename suffix, e.g. additional floor 5 ->
#                    community_master_table_floor5.csv +
#                    gender_support_review_floor5.csv (+ _inclusive
#                    variants). The PRIMARY floor keeps the standard
#                    filenames, so nothing downstream changes unless a
#                    config consumes the new files. hypothesis_tests v0.2.2
#                    consumes the floor-5 table as the coverage variant
#                    "floor5" (conservative coverage, memo floor 5) so the
#                    H6 gender-difference series and the paired Wilcoxon
#                    tests can be compared floor 3 vs floor 5.
#        Date     : 2026-11-30
#        Version  : 1.3.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Gender-disaggregated memo indices ("differences by
#                    gender" in the analyses): per-gender variants of the
#                    stance shares, aspiration share, gap indices and the
#                    norm-endorsement score, plus explicit female-minus-male
#                    gender-difference columns and a per-gender support-floor
#                    review table (minimum_gender_support, default 3
#                    fragments per indicator family; communities below the
#                    floor get NaN for that family-gender index and a review
#                    row). The direction-aware norm-endorsement score is now
#                    built HERE (pooled + per gender) instead of only
#                    inside memo_figures.py, so downstream scripts
#                    (hypothesis_tests gender-difference tests) can use it
#                    from one auditable source; memo_figures.py v1.1.0
#                    prefers the memo-table columns and keeps its in-script
#                    computation as a backward-compatible fallback.
#                    Consensus and flux stay POOLED: the per
#                    question x gender support is below the 5-fragment
#                    minimum in almost all communities (documented in the
#                    run report).
#        Date     : 2026-11-30
#        Version  : 1.2.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Gap classification matching fixed on the real data.
#                    Real classifications read "a discrepancy ...
#                    (~wide gap: e.g. ...)\" / \"(~small gap: e.g. ...)\" /
#                    \"no discrepancy ...\", so the v1.1.x startswith matching
#                    only ever fired for the "no discrepancy" key: wide_gap_share
#                    and mean_gap_severity came out CONSTANT ZERO in all
#                    communities (fig 07 y-axis collapsed, Spearman
#                    undefined, validation correlations missing). _gap_score
#                    now uses containment matching (consistent with
#                    master_table.py), and gap_wide_soft uses the
#                    max-severity gap_classifiers key(s) as containment
#                    markers instead of startswith("wide gap"). Same bug
#                    class as the mediation v0.1.3 wide-gap fix;
#                    master_table was already correct.
#        Date     : 2026-11-30
#        Version  : 1.1.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Consensus and flux ported from the original exploratory
#                    low_hanging_fruit.py to be faithful to the memo
#                    figures: (a) norm consensus is now computed per
#                    community x standardized question (context_id, min
#                    group fragments) and averaged over questions, instead
#                    of pooling all norm fragments of a community;
#                    (b) norm flux now classifies each fragment's question
#                    type by configurable regex (injunctive vs descriptive)
#                    and measures the centroid TF-IDF distance between the
#                    descriptive and injunctive RESPONSE texts (what people
#                    say), with the context_type mapping as fallback;
#                    (c) gap severity classifier now also matches the real
#                    "no discrepancy" label (49 conservative records were
#                    previously NaN).
#        Date     : 2026-11-30
#        Version  : 1.0.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Initial version. Regenerates the memo index table
#                    (shrunk shares, gap indices, consensus, flux) from the
#                    flat inference results so memo figures are
#                    reproducible from repo code.
r"""
Builds the memo community index table (community_master_table.csv) from the
flat inference results. Shares are probability-weighted soft counts with
empirical-Bayes shrinkage toward the country mean; consensus is the mean
pairwise TF-IDF cosine between responses to the same standardized question,
averaged over questions; flux is 1 minus the centroid cosine between the
community's descriptive and injunctive response texts. From v1.3.0 the
stance shares, aspiration share, gap indices and norm-endorsement score are
also computed per respondent gender with a per-family support floor, plus
explicit female-minus-male gender-difference columns. v1.3.1: the floor is
a parameter and additional_support_floors emits extra _floor<n> tables for
the support-floor sensitivity comparison. v1.4.0: four new expert-methods
index families (norm_prevalence, norm_rigidity, gap_prevalence,
gap_intensity; pooled + per gender + gender differences) with a conditional
small-denominator guard for rigidity and intensity. v1.4.1: the aspiration
share shrinks on its own denominator (total_soft), closing the last
mismatched EB weight.
"""
#        Remarks   :
r"""
Run as:
    python scripts\build_memo_indices.py --project-dir C:\QDP_projects\GDR_Analysis_20261129
Output: outputs/memo_indices/community_master_table.csv (+ _inclusive variant)
       outputs/memo_indices/gender_support_review.csv (+ _inclusive variant)
       outputs/memo_indices/community_master_table_floor<n>.csv for every
       floor in additional_support_floors (+ _inclusive variants)
Inputs: input_data/<variant>_flat_inference_results.csv
The memo_figures.py specific config points at this output (path
memo_indices_master), so run this script BEFORE memo_figures.py AND before
hypothesis_tests.py (the v0.2.0 gender-difference tests read the memo table).
The descriptive/injunctive regex mapping is the documented default for the
plan section 1a review at gate D-B; confirm or override it there.
"""

#! <%GTREE 0 Documentation%>
#! <%GTREE 0.1 purpose%>
# Regenerate the memo index table with transparent, config-driven code:
# stance shares (shrunk), aspiration share, gap severity and wide-gap share,
# question-level norm consensus, descriptive-vs-injunctive norm flux, and
# the direction-aware norm-endorsement score - pooled AND per
# respondent gender, with female-minus-male gender-difference columns.
# v1.3.1: support-floor sensitivity variants (additional_support_floors).
# v1.4.0: norm prevalence/rigidity and gap prevalence/intensity
# (expert-methods adoption, plan v2.0.4 amendment e).

#! <%GTREE 0.2 requirements%>
# Python 3.10+; pandas, numpy, scikit-learn (TF-IDF).

#! <%GTREE 0.3 datainput%>
#! <%GTREE 0.3.1 Configuration Files%>
# config/build_memo_indices_config.json ->
# config/specific_config/build_memo_indices_specific.json

#! <%GTREE 0.3.2 Data files%>
# input_data/<variant>_flat_inference_results.csv (flat classified fragments;
#     needs a gender column for the per-gender indices)

#! <%GTREE 0.4 output%>
# outputs/memo_indices/community_master_table.csv        (conservative)
# outputs/memo_indices/community_master_table_inclusive.csv
# outputs/memo_indices/gender_support_review.csv          (conservative)
# outputs/memo_indices/gender_support_review_inclusive.csv
# outputs/memo_indices/community_master_table_floor<n>.csv for every floor
#     in additional_support_floors (+ _inclusive variants)  (v1.3.1)
# pooled columns: community_code, country, n_fragments,
#     shrunk_egalitarian_share, shrunk_restrictive_share,
#     shrunk_aspiration_share, wide_gap_share, mean_gap_severity,
#     norm_consensus, norm_consensus_n_questions, norm_flux, norm_endorsement
# per-gender columns (floor-gated, <gender> in female/male):
#     n_fragments_<gender>, shrunk_egalitarian_share_<gender>,
#     shrunk_restrictive_share_<gender>, shrunk_aspiration_share_<gender>,
#     wide_gap_share_<gender>, mean_gap_severity_<gender>,
#     norm_endorsement_<gender>
# gender-difference columns (female minus male):
#     egalitarian_share_gender_difference, restrictive_share_gender_difference,
#     aspiration_share_gender_difference, wide_gap_share_gender_difference,
#     mean_gap_severity_gender_difference, norm_endorsement_gender_difference
# v1.4.0 expert-methods families (pooled + per gender + gender difference):
#     norm_prevalence, norm_rigidity, gap_prevalence, gap_intensity
#     (rigidity/intensity NaN when the present-fragment count <
#     conditional_min_support; see the review table)

#! <%GTREE 0.5 code structure%>
# 1 initialization -> 2 index functions (stance/gap/endorsement/consensus/flux)
# -> 3 main: per variant and per support floor, aggregate fragments to
#    community per gender group, apply floors, shrink, pivot wide,
#    write table + support review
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
        "nuancing_weight": 0.5,
        "restrictive_prefixes": ["confirming"],
        "egalitarian_prefixes": ["opposing"],
        "nuancing_prefixes": ["nuancing"],
        "indicator_family_rules": {
            "norms": "perceptions of gender norms",
            "gap": "aspiration-attainment gap",
            "aspirations": "occupational aspirations",
            "gender_equality": "gender equality"
        },
        "gap_classifiers": {"no gap": 0.0, "no discrepancy": 0.0,
                            "small gap": 1.0, "wide gap": 2.0},
        "eb_prior_strength": 10.0,
        "text_column": "text_fragment",
        "context_text_column": "context_text",
        "context_type_column": "context_type",
        "context_id_column": "context_id",
        "consensus_min_group": 5,
        "flux_min_group": 5,
        "flux_method": "regex",              # "regex" (memo-faithful) or "context_type"
        "injunctive_regex": "\\bshould\\b|\\bmust\\b",
        "descriptive_regex": "\\bdo\\b|\\bis\\b|are",
        "descriptive_context_types": ["vignette", "context", "descriptive"],
        "injunctive_context_types": ["injunctive", "prescriptive", "norm"],
        "gender_column": "gender",
        "gender_values": ["female", "male"],
        "minimum_gender_support": 3,
        "additional_support_floors": [],     # v1.3.1: extra _floor<n> tables
        "conditional_min_support": 2,        # v1.4.0: rigidity/intensity guard
        "endorsement_weights": {"confirming": 1.0, "nuancing": 0.5, "opposing": -1.0},
        "endorsement_indicator_prefix": "Perceptions of gender norms",
        "endorsement_exclude_indicator_suffix": "gender equality",
        "seed": 42
    }
}


def load_and_validate_configs():
    """Load and validate all configuration files for script."""
    logger.info("Loading and validating configurations...")
    parser = argparse.ArgumentParser(description="Memo community index table builder")
    parser.add_argument("--project-dir", required=True)
    args = parser.parse_args()
    if _HAS_SRC:
        return load_project_configs(args.project_dir, "build_memo_indices",
                                    defaults={(("run_time_config", k)): v for k, v in DEFAULTS["run_time_config"].items()})
    raise RuntimeError("src.data_engineering.project_config not available")

#! <%GTREE 1.6 manage warnings%>
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

#! <%GTREE 2 functions%>

# <%GTREE 2.1 family and stance assignment (shared conventions)%>
def family_of(indicator, rules):
    """Family for an indicator given substring rules (first match wins)."""
    ind = str(indicator).lower()
    for fam, sub in rules.items():
        if sub.lower() in ind:
            return fam
    return "other"


def stance_of(classification, rc):
    """Stance weight for a classification text, else NaN."""
    cl = str(classification).lower()
    for pref in rc["restrictive_prefixes"]:
        if cl.startswith(pref):
            return 1.0
    for pref in rc["egalitarian_prefixes"]:
        if cl.startswith(pref):
            return -1.0
    for pref in rc["nuancing_prefixes"]:
        if cl.startswith(pref):
            return float(rc["nuancing_weight"])
    return np.nan


# <%GTREE 2.2 empirical-Bayes shrinkage of a share toward country mean%>
def eb_shrink_share(df, share_col, prior_strength, weight_col="n_soft"):
    """Shrink a community share toward its country mean with weight
    n / (n + k) where n is the soft support behind the share. v1.3.0: shrinks
    within country x gender group when the frame carries a _group column
    (per-gender indices shrink toward the country mean of that gender).
    v1.4.0: the soft-support column is a parameter (the new conditional
    constructs shrink on their own denominators: norm_total_soft,
    norm_present_soft, gap_soft_total, gap_present_soft). v1.4.1: the
    aspiration share also passes its own denominator (total_soft);
    the n_soft default now only backs the two stance shares."""
    group_cols = ["country", "_group"] if "_group" in df.columns else ["country"]
    country_mean = df.groupby(group_cols)[share_col].transform("mean")
    w = df[weight_col] / (df[weight_col] + float(prior_strength))
    return w * df[share_col] + (1 - w) * country_mean

# <%GTREE 2.3 question-level norm consensus (mean pairwise TF-IDF cosine)%>
def consensus_scores(flat, rc):
    """Norm consensus, ported from low_hanging_fruit.py: within a community,
    how homogeneous are responses to the same standardized question? Mean
    pairwise TF-IDF cosine among fragments sharing a context_id (min group),
    then averaged over questions per community. Returns a community-level
    DataFrame with norm_consensus and the number of eligible questions.
    POOLED by design in v1.3.0: per question x gender support is below the
    minimum group in almost all communities."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    frag = flat.drop_duplicates(
        subset=["community_code", rc["context_id_column"], rc["text_column"]])
    recs = []
    for (comm, _ctx), g in frag.groupby(
            ["community_code", rc["context_id_column"]]):
        texts = g[rc["text_column"]].tolist()
        if len(texts) < int(rc["consensus_min_group"]):
            continue
        try:
            vec = TfidfVectorizer(stop_words="english", min_df=1).fit_transform(texts)
        except ValueError:
            continue
        sim = cosine_similarity(vec)
        iu = np.triu_indices_from(sim, k=1)
        recs.append({"community_code": comm,
                     "mean_pairwise_similarity": float(sim[iu].mean())})
    cons = pd.DataFrame(recs)
    if not len(cons):
        return pd.DataFrame(columns=["community_code", "norm_consensus",
                                     "norm_consensus_n_questions"])
    return cons.groupby("community_code")["mean_pairwise_similarity"].agg(
        norm_consensus="mean", norm_consensus_n_questions="size").reset_index()

# <%GTREE 2.4 descriptive-vs-injunctive norm flux (response-text centroids)%>
def flux_scores(flat, rc):
    """Norm flux, ported from low_hanging_fruit.py: classify each fragment's
    question type from its question text (regex: should/must = injunctive;
    do/is/are = descriptive; configurable), then measure 1 - centroid TF-IDF
    cosine between the descriptive and injunctive RESPONSE texts per
    community (min group each side). Falls back to the explicit context_type
    mapping when the regex yields too few fragments on a side. POOLED by
    design in v1.3.0 (same support argument as consensus)."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    df = flat.copy()
    if rc.get("flux_method", "regex") == "regex":
        inj = df[rc["context_text_column"]].astype(str).str.contains(
            rc["injunctive_regex"], case=False, regex=True, na=False)
        desc = df[rc["context_text_column"]].astype(str).str.contains(
            rc["descriptive_regex"], case=False, regex=True, na=False)
        df["qtype"] = np.where(inj, "injunctive", np.where(desc, "descriptive", "other"))
    else:
        ctypes = df[rc["context_type_column"]].astype(str).str.lower()
        df["qtype"] = np.where(
            ctypes.isin([c.lower() for c in rc["injunctive_context_types"]]),
            "injunctive", np.where(
            ctypes.isin([c.lower() for c in rc["descriptive_context_types"]]),
            "descriptive", "other"))
    frag = df[df["qtype"].isin(["descriptive", "injunctive"])].drop_duplicates(
        subset=["community_code", rc["context_id_column"], rc["text_column"], "qtype"])
    min_g = int(rc["flux_min_group"])
    recs = []
    for comm, g in frag.groupby("community_code"):
        d = g.loc[g["qtype"] == "descriptive", rc["text_column"]].tolist()
        j = g.loc[g["qtype"] == "injunctive", rc["text_column"]].tolist()
        if len(d) < min_g or len(j) < min_g:
            recs.append({"community_code": comm, "norm_flux": np.nan})
            continue
        try:
            vec = TfidfVectorizer(stop_words="english", min_df=1)
            X = vec.fit_transform(d + j)
        except ValueError:
            recs.append({"community_code": comm, "norm_flux": np.nan})
            continue
        cd = cosine_similarity(np.asarray(X[:len(d)].mean(axis=0)),
                                np.asarray(X[len(d):].mean(axis=0)))[0, 0]
        recs.append({"community_code": comm, "norm_flux": float(1.0 - cd)})
    if not len(recs):
        # v1.4.0 fix: no eligible fragments at all -> schema-correct empty
        # frame (a column-less frame crashed the downstream merge)
        return pd.DataFrame(columns=["community_code", "norm_flux"])
    return pd.DataFrame(recs).drop_duplicates(subset=["community_code"])


# <%GTREE 2.5 gap severity score (v1.2.0: containment matching)%>
def _gap_score(row, rc):
    """Numeric gap severity for a classification text via gap_classifiers.
    v1.2.0: containment match - real classifications read
    "a discrepancy ... (~wide gap: e.g. ...)" / "no discrepancy ...", so the
    v1.1.x startswith match never fired for the wide/small keys."""
    cl = str(row["predicted_classification"]).lower()
    for name, val in rc["gap_classifiers"].items():
        if name in cl:
            return float(val)
    return np.nan


def _wide_gap_keys(rc):
    """gap_classifiers key(s) carrying the maximum severity (v1.2.0), used
    as containment markers for the wide-gap share."""
    max_val = max(rc["gap_classifiers"].values())
    return [k for k, v in rc["gap_classifiers"].items() if v == max_val]


# <%GTREE 2.6 direction-aware norm endorsement (pooled + per gender, v1.3.0)%>
def endorsement_scores(flat, rc):
    """Direction-aware norm endorsement per community, pooled and per
    respondent gender (v1.3.0, moved from memo_figures.py so the full memo
    index set lives in one auditable place; memo_figures v1.1.0 prefers
    these memo-table columns).

    Weighted mean of endorsement scores (confirming=+1, nuancing=+0.5,
    opposing=-1 by default, configurable) over norm-tagged fragments,
    excluding the dichotomous gender-equality indicator. Weights are
    classification probabilities. Returns one row per community with
    norm_endorsement, norm_endorsement_<gender> for each configured gender
    value, and norm_endorsement_gender_difference (female - male)."""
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
    gvals = rc.get("gender_values", ["female", "male"])
    for g in gvals:
        if "_gender" in norm.columns:
            sub = norm[norm["_gender"] == g]
        else:
            sub = norm.iloc[0:0]
        gagg = sub.groupby("community_code").agg(
            _dw=("_dw", "sum"), _w=("w", "sum")).reset_index()
        gagg[f"norm_endorsement_{g}"] = gagg["_dw"] / gagg["_w"]
        out = out.merge(gagg[["community_code", f"norm_endorsement_{g}"]],
                        on="community_code", how="left")
    if "female" in gvals and "male" in gvals and \
            "norm_endorsement_female" in out.columns and \
            "norm_endorsement_male" in out.columns:
        out["norm_endorsement_gender_difference"] = (
            out["norm_endorsement_female"] - out["norm_endorsement_male"])
    return out


# <%GTREE 2.7 raw soft-count index quantities for one fragment frame%>
def _soft_indices(grp, rc, wide_keys):
    """Raw soft-count quantities for one community's fragments (optionally
    restricted to one respondent gender). Returns the raw shares plus the
    fragment support behind each indicator family (used by the per-gender
    support floor and the review table)."""
    gnorm = grp[grp["family"].isin(["norms", "gender_equality"])]
    soft = {}
    for name, val in (("restrictive", 1.0), ("egalitarian", -1.0),
                      ("nuancing", float(rc["nuancing_weight"]))):
        sub = gnorm[gnorm["stance"] == val]
        soft[name] = float(sub["classification_probability"].sum())
    denom = soft["restrictive"] + soft["egalitarian"] + soft["nuancing"]
    # v1.4.0 expert constructs: prevalence/rigidity soft counts over the
    # SAME stance-classified norm base as the stance shares, but with
    # nuancing counting FULLY (plan v2.0.4 amendment e convention)
    nw = float(rc["nuancing_weight"])
    confirm = gnorm[gnorm["stance"] == 1.0]
    nuance = gnorm[gnorm["stance"] == nw] if nw not in (1.0, -1.0) \
        else gnorm.iloc[0:0]
    oppose = gnorm[gnorm["stance"] == -1.0]
    soft_confirm = float(confirm["classification_probability"].sum())
    soft_nuance = float(nuance["classification_probability"].sum())
    soft_oppose = float(oppose["classification_probability"].sum())
    n_norm_present = int(len(confirm) + len(nuance))
    gap_grp = grp[grp["family"] == "gap"]
    gap_soft_total = float(gap_grp["classification_probability"].sum())
    gap_mean_severity_raw = float(np.nansum(
        gap_grp.apply(lambda r: _gap_score(r, rc) * r["classification_probability"], axis=1)))
    gap_wide_soft = float(gap_grp.loc[
        gap_grp["predicted_classification"].str.lower().apply(
            lambda c: any(k in str(c) for k in wide_keys)),
        "classification_probability"].sum())
    # v1.4.0: gap severity buckets for prevalence (wide+small vs no gap)
    # and intensity (wide vs small); small = severity strictly between the
    # no-gap minimum and the wide-gap maximum
    gap_scores = gap_grp.apply(lambda r: _gap_score(r, rc), axis=1)
    max_sev = max(rc["gap_classifiers"].values())
    min_sev = min(rc["gap_classifiers"].values())
    gap_small_soft = float(gap_grp.loc[(gap_scores > min_sev) &
                                       (gap_scores < max_sev),
                                       "classification_probability"].sum())
    gap_no_soft = float(gap_grp.loc[gap_scores == min_sev,
                                    "classification_probability"].sum())
    n_gap_present = int((gap_scores > min_sev).sum())
    asp_grp = grp[grp["family"] == "aspirations"]
    return {
        "n_fragments": len(grp),
        "n_norm": len(gnorm),
        "n_asp": len(asp_grp),
        "n_gap": len(gap_grp),
        "n_soft": max(denom, 1e-9),
        "raw_restrictive_share": soft["restrictive"] / denom if denom else np.nan,
        "raw_egalitarian_share": soft["egalitarian"] / denom if denom else np.nan,
        "aspiration_soft": float(asp_grp["indicator_probability"].sum()),
        "total_soft": float(grp["indicator_probability"].sum()),
        "gap_soft_total": gap_soft_total,
        "gap_mean_severity_raw": gap_mean_severity_raw if len(gap_grp) else np.nan,
        "gap_wide_soft": gap_wide_soft,
        "n_norm_present": n_norm_present,
        "norm_confirm_soft": soft_confirm,
        "norm_nuance_soft": soft_nuance,
        "norm_oppose_soft": soft_oppose,
        "norm_total_soft": soft_confirm + soft_nuance + soft_oppose,
        "norm_present_soft": soft_confirm + soft_nuance,
        "gap_small_soft": gap_small_soft,
        "gap_no_soft": gap_no_soft,
        "gap_present_soft": gap_wide_soft + gap_small_soft,
        "n_gap_present": n_gap_present,
    }


#! <%GTREE 3 main%>
def build_variant_table(flat, rc, floor=None):
    """Aggregate fragments to the community memo index table, pooled and per
    respondent gender. Returns (table, gender_support_review). v1.3.1: the
    per-gender support floor is a parameter (support-floor sensitivity
    variants); default = run_time_config.minimum_gender_support."""
    rules = rc["indicator_family_rules"]
    wide_keys = _wide_gap_keys(rc)
    floor = int(rc.get("minimum_gender_support", 3)) if floor is None else int(floor)
    gcol = rc.get("gender_column", "gender")
    gvals = list(rc.get("gender_values", ["female", "male"]))
    flat = flat.assign(family=flat["predicted_indicator"].apply(
        lambda i: family_of(i, rules)))
    flat = flat.assign(stance=flat["predicted_classification"].apply(
        lambda c: stance_of(c, rc)))
    if gcol in flat.columns:
        g = flat[gcol].astype(str).str.strip().str.lower()
        unknown = int((~g.isin(gvals)).sum())
        if unknown:
            logger.warning("%d fragments have a gender value outside %s "
                          "(pooled indices include them, per-gender indices "
                          "do not)", unknown, gvals)
        flat = flat.assign(_gender=g.where(g.isin(gvals), "unknown"))
        groups = [("all", None)] + [(g, g) for g in gvals]
    else:
        logger.warning("gender column '%s' not in the flat inference results "
                      "-> per-gender indices and gender differences are all "
                      "NaN (pooled indices unaffected)", gcol)
        flat = flat.assign(_gender="unknown")
        groups = [("all", None)]
    norm_mask = flat["family"].isin(["norms", "gender_equality"])

    # long form: one row per community x gender group with raw quantities
    long_rows = []
    for code, grp in flat.groupby("community_code"):
        country = grp["country"].iloc[0]
        for gname, gfilter in groups:
            sub = grp if gfilter is None else grp[grp["_gender"] == gname]
            long_rows.append({"community_code": code, "country": country,
                              "_group": gname,
                              **_soft_indices(sub, rc, wide_keys)})
    long = pd.DataFrame(long_rows)

    # v1.4.0 expert constructs (plan v2.0.4 amendment e), raw shares before
    # floors and shrinkage: norm prevalence/rigidity and gap
    # prevalence/intensity
    cond_min = int(rc.get("conditional_min_support", 2))
    long["raw_norm_prevalence"] = long["norm_present_soft"] / \
        long["norm_total_soft"].replace(0, np.nan)
    long["raw_norm_rigidity"] = long["norm_confirm_soft"] / \
        long["norm_present_soft"].replace(0, np.nan)
    long["raw_gap_prevalence"] = long["gap_present_soft"] / \
        long["gap_soft_total"].replace(0, np.nan)
    long["raw_gap_intensity"] = long["gap_wide_soft"] / \
        long["gap_present_soft"].replace(0, np.nan)
    # conditional small-denominator guard: a rigidity/intensity built on
    # fewer than conditional_min_support present fragments is pure noise;
    # applies pooled AND per gender (prevalence denominators are the full
    # family support and follow the family floor only)
    long.loc[long["n_norm_present"] < cond_min, "raw_norm_rigidity"] = np.nan
    long.loc[long["n_gap_present"] < cond_min, "raw_gap_intensity"] = np.nan

    # per-gender support floor: family-specific, gender groups only
    is_g = long["_group"] != "all"
    if floor > 0:
        stance_cols = ["raw_restrictive_share", "raw_egalitarian_share"]
        long.loc[is_g & (long["n_norm"] < floor),
                 stance_cols + ["raw_norm_prevalence",
                                "raw_norm_rigidity"]] = np.nan
        long.loc[is_g & (long["n_asp"] < floor), "aspiration_soft"] = np.nan
        long.loc[is_g & (long["n_gap"] < floor),
                 ["gap_soft_total", "gap_mean_severity_raw", "gap_wide_soft",
                  "gap_small_soft", "gap_no_soft", "gap_present_soft",
                  "raw_gap_prevalence", "raw_gap_intensity"]] = np.nan

    # shrinkage within country x gender group
    long["shrunk_restrictive_share"] = eb_shrink_share(
        long, "raw_restrictive_share", rc["eb_prior_strength"])
    long["shrunk_egalitarian_share"] = eb_shrink_share(
        long, "raw_egalitarian_share", rc["eb_prior_strength"])
    long["raw_aspiration_share"] = long["aspiration_soft"] / long["total_soft"].replace(0, np.nan)
    # v1.4.1: shrinkage on the aspiration share's own soft denominator
    long["shrunk_aspiration_share"] = eb_shrink_share(
        long, "raw_aspiration_share", rc["eb_prior_strength"],
        weight_col="total_soft")
    long["wide_gap_share"] = long["gap_wide_soft"] / long["gap_soft_total"].replace(0, np.nan)
    long["mean_gap_severity"] = long["gap_mean_severity_raw"] / long["gap_soft_total"].replace(0, np.nan)
    # v1.4.0: shrinkage on each construct's own soft denominator
    long["norm_prevalence"] = eb_shrink_share(
        long, "raw_norm_prevalence", rc["eb_prior_strength"],
        weight_col="norm_total_soft")
    long["norm_rigidity"] = eb_shrink_share(
        long, "raw_norm_rigidity", rc["eb_prior_strength"],
        weight_col="norm_present_soft")
    long["gap_prevalence"] = eb_shrink_share(
        long, "raw_gap_prevalence", rc["eb_prior_strength"],
        weight_col="gap_soft_total")
    long["gap_intensity"] = eb_shrink_share(
        long, "raw_gap_intensity", rc["eb_prior_strength"],
        weight_col="gap_present_soft")

    # gender support review table (per community x gender x family floor)
    review = long[is_g][["community_code", "country", "_group",
                         "n_fragments", "n_norm", "n_asp", "n_gap",
                         "n_norm_present", "n_gap_present"]].copy()
    review = review.rename(columns={"_group": "gender"})
    review["minimum_gender_support"] = floor
    review["norm_floor_met"] = review["n_norm"] >= floor
    review["asp_floor_met"] = review["n_asp"] >= floor
    review["gap_floor_met"] = review["n_gap"] >= floor
    review["conditional_min_support"] = cond_min
    review["norm_present_floor_met"] = review["n_norm_present"] >= cond_min
    review["gap_present_floor_met"] = review["n_gap_present"] >= cond_min

    # pooled block (column names unchanged from v1.2.0 for compatibility)
    pooled = long[long["_group"] == "all"].copy()
    cons = consensus_scores(flat[norm_mask], rc)
    flux = flux_scores(flat, rc)
    endo = endorsement_scores(flat, rc)
    pooled = pooled.merge(cons, on="community_code", how="left").merge(
        flux, on="community_code", how="left").merge(
        endo, on="community_code", how="left")
    out = pooled[["community_code", "country", "n_fragments",
                  "shrunk_egalitarian_share", "shrunk_restrictive_share",
                  "shrunk_aspiration_share", "wide_gap_share",
                  "mean_gap_severity", "norm_consensus",
                  "norm_consensus_n_questions", "norm_flux",
                  "norm_prevalence", "norm_rigidity",
                  "gap_prevalence", "gap_intensity"]].copy()
    if "norm_endorsement" in pooled.columns:
        out["norm_endorsement"] = pooled["norm_endorsement"]

    # per-gender blocks + gender differences (female - male)
    diff_pairs = []
    per_gender_cols = ["n_fragments", "shrunk_egalitarian_share",
                       "shrunk_restrictive_share", "shrunk_aspiration_share",
                       "wide_gap_share", "mean_gap_severity",
                       "norm_prevalence", "norm_rigidity",
                       "gap_prevalence", "gap_intensity"]
    endo_gender_cols = [f"norm_endorsement_{g}" for g in gvals
                         if f"norm_endorsement_{g}" in endo.columns]
    gender_frames = {}
    for g in gvals:
        sub = long[long["_group"] == g]
        block = sub[["community_code"] + per_gender_cols].copy()
        block.columns = ["community_code"] + [f"{c}_{g}" for c in per_gender_cols]
        gender_frames[g] = block
        out = out.merge(block, on="community_code", how="left")
    if endo_gender_cols:
        out = out.merge(endo[["community_code"] + endo_gender_cols],
                        on="community_code", how="left")
    diff_map = {
        "egalitarian_share": "shrunk_egalitarian_share",
        "restrictive_share": "shrunk_restrictive_share",
        "aspiration_share": "shrunk_aspiration_share",
        "wide_gap_share": "wide_gap_share",
        "mean_gap_severity": "mean_gap_severity",
        "norm_endorsement": "norm_endorsement",
        "norm_prevalence": "norm_prevalence",
        "norm_rigidity": "norm_rigidity",
        "gap_prevalence": "gap_prevalence",
        "gap_intensity": "gap_intensity",
    }
    if "female" in gvals and "male" in gvals:
        for label, col in diff_map.items():
            f_col = f"{col}_female" if label != "norm_endorsement" else "norm_endorsement_female"
            m_col = f"{col}_male" if label != "norm_endorsement" else "norm_endorsement_male"
            if f_col in out.columns and m_col in out.columns:
                out[f"{label}_gender_difference"] = out[f_col] - out[m_col]
                diff_pairs.append(f"{label}_gender_difference")
    return out, review


def main(configs):
    """Main: build the memo index table per coverage variant and per
    support floor (v1.3.1)."""
    logger.info("running main method...")
    rc = configs["run_time_config"]
    outdir = Path(configs["project_dir"] / configs["directories"]["output_subdir"])
    outdir.mkdir(parents=True, exist_ok=True)
    inference_paths = configs["paths"]["inference_results"]
    primary_floor = int(rc.get("minimum_gender_support", 3))
    floors = [primary_floor]
    for f in rc.get("additional_support_floors", []):
        f = int(f)
        if f not in floors:
            floors.append(f)
    for variant, rel in inference_paths.items():
        src = Path(configs["project_dir"]) / Path(rel)
        if not src.exists():
            logger.warning("inference results for variant '%s' missing: %s",
                           variant, src)
            continue
        flat = pd.read_csv(src)
        for floor in floors:
            table, review = build_variant_table(flat, rc, floor)
            suffix = "" if variant == "conservative" else f"_{variant}"
            fsuffix = "" if floor == primary_floor else f"_floor{floor}"
            out = outdir / f"community_master_table{suffix}{fsuffix}.csv"
            table.to_csv(out, index=False)
            rev = outdir / f"gender_support_review{suffix}{fsuffix}.csv"
            review.to_csv(rev, index=False)
            below = int((~review["norm_floor_met"] | ~review["asp_floor_met"]
                         | ~review["gap_floor_met"]).sum())
            logger.info("variant '%s' (support floor %d): %d communities -> "
                        "%s (%d community-gender rows below the support "
                        "floor -> %s)", variant, floor, len(table), out,
                        below, rev)
    logger.info("build_memo_indices done -> %s", outdir)


if __name__ == "__main__":
    configs = load_and_validate_configs()
    main(configs)
    if _HAS_SRC:
        log_run_completion(configs["project_dir"], "build_memo_indices",
                           Path(str(configs["specific_config_file"])).name)

#============================   End Of File   ================================
