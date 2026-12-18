#<%REGION File header%>
#=============================================================================
# File      : typology_ml.py
# Author    : Gideon Kruseman (info@gkruseman.nl)
# Version   : 0.3.3
# Date      : 2026-12-02
# Change log:
#        Date     : 2026-12-02
#        Version  : 0.3.3
#        Author   : Gideon Kruseman / Vibe
#        Changes  : norms_in_flux KeyError fix (user report: the real
#                    rerun crashed with KeyError: Column not found:
#                    norm_stance): the function grouped on a column
#                    named norm_stance that has never existed in the
#                    step-A fragment_scores file. The actual column is
#                    stance (written by master_table.py
#                    score_fragments: +1 restrictive, -1 egalitarian,
#                    nuancing weight 0.5, gap scores 0-2, NaN for
#                    aspirations). The bug was latent and never fired
#                    before: the indicator_context guard skipped this
#                    branch in every previous run. Fix: both groupby
#                    calls now reference the existing stance column.
#                    No other logic, output schema or configuration
#                    changes.
#        Date     : 2026-11-30
#        Version  : 0.3.2
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Lasso convergence fix (user report: the real rerun
#                    spammed the console with sklearn ConvergenceWarning
#                    "Objective did not converge" from the predictive
#                    arm): LassoCV's DEFAULT max_iter (1000) hit its
#                    iteration cap on the real index profile, i.e. the
#                    lasso fits did NOT converge -> the lasso side of
#                    predictive_model_metrics was unreliable AND each
#                    of the ~100 permutation x 11 LOCO refits printed
#                    a warning. Fixes: (1) new run_time_config key
#                    lasso_max_iter (default 100000) passed to LassoCV
#                    - with the scaler already in the pipeline, the
#                    coordinate-descent fits converge at the higher
#                    cap; (2) the remaining residual warnings are
#                    captured and COUNTED per predictive arm (they no
#                    longer reach the console); the count is logged as
#                    a single warning line and recorded in
#                    typology_ml_report.json under
#                    predictive_models/<outcome>/convergence_warnings,
#                    so non-convergence is auditable instead of noisy.
#                    The random-forest side is unaffected. The
#                    typology/stability arms are unaffected (they run
#                    before the predictive arm and use no lasso).
#        Date     : 2026-11-30
#        Version  : 0.3.1
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Bug fix (user request: the pooled typology map
#                    partially clustered on the official climate):
#                    the pooled clustering profile was ALL numeric
#                    Step A master columns, which includes the
#                    official lopez_* validation scores
#                    (lopez_gender_climate, lopez_opportunity,
#                    lopez_connectivity and the country-id
#                    constant lopez_official_country) and the
#                    support counts; the gender frames never
#                    included them. The pooled profile now excludes
#                    configurable prefixes (new run_time_config key
#                    pooled_feature_exclude_prefixes, default
#                    lopez_, support_, n_fragments), mirroring the
#                    gender-frame exclusions, so the pooled map
#                    clusters on the model-derived index profile
#                    only. This changes the pooled typology results
#                    by design; the cluster stability arm (v0.3.0)
#                    runs on the same corrected profile.
#        Date     : 2026-11-30
#        Version  : 0.3.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Plan section 5 adequacy items implemented (user request
#                    "prepare the code for typology cluster stability +
#                    lasso/RF arm"):
#                    (1) CLUSTER STABILITY (plan section 5 requirement):
#                    bootstrap cluster stability (Hennig/fpc clusterboot
#                    convention) for the pooled AND the gender-split
#                    typologies. B community resamples (with replacement)
#                    refit k-means with the same k; each original cluster is
#                    matched to its most similar resample cluster by the
#                    Jaccard overlap of member sets; reported per cluster as
#                    mean Jaccard, the recovery rate (share of resamples with
#                    Jaccard >= stability_recovery_threshold, fpc convention
#                    0.5) and a stable flag (mean Jaccard >= 0.75); output
#                    typology_cluster_stability.csv + per-frame summary in
#                    the run report. Plan rule applied: if any cluster of a
#                    frame is unstable, the map is presented as
#                    visualization only and cluster labels do not enter
#                    downstream interpretation (flagged in the report).
#                    (2) PREDICTIVE ARM REWRITTEN (the v0.2.0 stub used only
#                    the context controls as features and no honest CV):
#                    cross-validated lasso AND random forest predicting the
#                    configured community-level outcomes from the INDEX
#                    PROFILE (all numeric index columns minus the
#                    configured exclusions: official lopez_* scores are
#                    excluded from the features by default so the model
#                    cannot learn the target's own score family, support/
#                    count columns excluded). CV scheme: leave-one-country-
#                    out (config cv_scheme "loco", default; falls back to
#                    k-fold when country is absent or < 5 countries);
#                    median imputation INSIDE the training folds (pipeline,
#                    no leakage); metrics LOCO R2, Spearman(pred, observed),
#                    RMSE, n. Model significance: target-permutation test
#                    (n_permutations resamples of y through the same CV
#                    scheme; empirical p = (1 + #{perm >= obs}) / (B + 1)).
#                    Feature evidence: full-sample permutation importance
#                    (n_repeats configurable) written to
#                    predictive_feature_importance.csv; variable-importance
#                    evidence, not causal (plan section 5 wording). Outputs
#                    predictive_model_metrics.csv (one row per outcome x
#                    model) + predictive_feature_importance.csv.
#        Date     : 2026-11-30
#        Version  : 0.2.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Gender-split community typology (user request
#                    "differences by gender"): when the memo index table
#                    (paths.memo_indices_master, build_memo_indices
#                    v1.3.0+) is configured, communities are ALSO clustered
#                    separately on their women's-fragments indices and on
#                    their men's-fragments indices (numeric columns ending
#                    in the gender suffix, support/count columns excluded),
#                    written to community_typology_female.csv /
#                    community_typology_male.csv, plus
#                    typology_gender_agreement.csv: the adjusted Rand index
#                    between the two clusterings and their crosstab (do
#                    women's and men's fragments place the same communities
#                    in the same social types?). The pooled typology is
#                    unchanged. community_typology refactored to take an
#                    explicit feature frame; run parameters (seed, cluster
#                    scan) identical for the pooled and gender typologies.
#        Date     : 2026-11-25
#        Version  : 0.1.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : initial draft, ML complement layer (memo Section 4.3)
r"""
ML approaches beyond traditional statistics: norm consensus (crystallization)
scores, unsupervised community typologies (pooled and, from v0.2.0, split by
respondent gender) WITH bootstrap cluster stability (Jaccard, v0.3.0), norm
co-occurrence lift network, descriptive-vs-injunctive "norms in flux" gaps,
and cross-validated regularized/ensemble predictive models (LOCO lasso/RF,
v0.3.0) with a target-permutation significance test and permutation
importance.
"""
#        Remarks   :
r"""
Run as:
    python scripts\typology_ml.py --project-dir C:\QDP_projects\GDR_Analysis_20261129
Output dir: outputs/typology_ml
The typology feature frames are the Step A analysis table's numeric columns
(pooled) and the per-gender index columns (gender frames, build_memo_indices
v1.3.0+ memo table merged). Cluster stability and the predictive arm consume
the same frames, so all three views (pooled/female/male typology, prediction
from the index profile) stay comparable.
"""

#! <%GTREE 0 Documentation%>
#! <%GTREE 0.1 purpose%>
# The ML complement to the team's traditional cluster analysis and Stata
# regressions: meaning-based (embedding/TF-IDF) constructs, bottom-up pattern
# discovery, non-linear predictive confirmation, and the input layers for the
# effect visualizations (Section 4.4 of the methods memo). v0.2.0 adds the
# gender-split typology question; v0.3.0 adds the plan section 5 cluster
# stability requirement (bootstrap Jaccard) and the lasso/RF predictive arm
# (LOCO CV + permutation test + permutation importance).

#! <%GTREE 0.2 requirements%>
# Python 3.10+; pandas, numpy, scipy (Spearman), scikit-learn (TF-IDF,
# clustering, imputation pipeline, lasso/RF, permutation importance,
# cross-validation, adjusted Rand index). Optional: umap-learn; falls back to
# PCA if unavailable. All offline.

#! <%GTREE 0.3 datainput%>
#! <%GTREE 0.3.1 Configuration Files%>
# config/typology_ml_config.json -> config/specific_config/typology_ml_specific.json

#! <%GTREE 0.3.2 Data files%>
# Step A outputs (master_table.py, fragment_scores.csv); community metadata;
# indicator_context file (for descriptive-vs-injunctive context-type pairs);
# outputs/memo_indices/community_master_table.csv (optional path key
#     memo_indices_master; per-gender index columns for the gender-split
#     typology, build_memo_indices v1.3.0+)

#! <%GTREE 0.4 output%>
# outputs/typology_ml/consensus_scores.csv        community norm crystallization
# outputs/typology_ml/community_typology.csv     k-means/UMAP cluster labels
# outputs/typology_ml/community_typology_female.csv   (v0.2.0, when enabled)
# outputs/typology_ml/community_typology_male.csv     (v0.2.0, when enabled)
# outputs/typology_ml/typology_gender_agreement.csv   (v0.0: ARI + crosstab)
# outputs/typology_ml/typology_cluster_stability.csv  (v0.3.0: bootstrap
#     Jaccard per cluster, pooled + gender frames)
# outputs/typology_ml/lift_network_edges.csv      norm co-occurrence lift table
# outputs/typology_ml/effect_typology_plot.png   UMAP/scatter scatter file
# outputs/typology_ml/norms_in_flux.csv           descriptive-vs-injunctive gap
# outputs/typology_ml/predictive_model_metrics.csv  (v0.3.0: LOCO R2 /
#     Spearman / RMSE + target-permutation p per outcome x model)
# outputs/typology_ml/predictive_feature_importance.csv (v0.3.0: full-sample
#     permutation importance per outcome x model x feature)
# outputs/typology_ml/typology_ml_report.json

#! <%GTREE 0.5 code structure%>
# 2.1 consensus (pairwise TF-IDF cosine within community)
# 2.2 typology (embedding profile clustering; UMAP -> PCA fallback; pooled
#     + per-gender frames, agreement via adjusted Rand index)
# 2.3 lift network (association rules over indicator co-occurrence)
# 2.4 descriptive-vs-injunctive gap ("norms in flux")
# 2.5 bootstrap cluster stability (Jaccard, Hennig/fpc convention)
# 2.6 LOCO lasso/RF predictive models + permutation test + importance
# 3 main orchestrates 2.1-2.6 and writes all outputs
#=============================================================================
#<%/REGION File header%>
#! <%GTREE 1 initialization%>
#! <%GTREE 1.1 import libraries%>
import argparse
import contextlib
import json
import logging
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestRegressor
from sklearn.exceptions import ConvergenceWarning
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LassoCV
from sklearn.metrics import r2_score
from sklearn.model_selection import KFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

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
        "seed": 42, "n_typology_clusters": 0,       # 0 = silhouette scan
        "consensus_norm_indicators": [], "coverage_variant": "conservative",            # CONFIRM indicator ids
        "descriptive_context_types": ["question", "question_what_is"],     # CONFIRM
        "injunctive_context_types": ["vignette", "question_what_should"],  # CONFIRM
        "gender_split_typology": True,
        "gender_values": ["female", "male"],
        "gender_feature_suffixes": {"female": "_female", "male": "_male"},
        "gender_feature_exclude_prefixes": ["support_", "n_fragments",
                                            "norm_consensus", "norm_flux",
                                            "asp_female_asp_", "asp_male_asp_"],
        "min_gender_features": 4,
        "min_gender_communities": 10,
        # ---- v0.3.0 cluster stability (plan section 5) ----
        "n_stability_bootstraps": 100,
        "stability_recovery_threshold": 0.5,   # fpc clusterboot "recovery"
        "stable_cluster_threshold": 0.75,      # mean Jaccard to call a cluster stable
        # ---- v0.3.0 predictive arm (plan section 5) ----
        "predictive_outcomes": [],             # CONFIRM: master table y cols
        "predictive_models": ["lasso", "random_forest"],
        "cv_scheme": "loco",                   # "loco" or "kfold"
        "cv_folds": 5,
        "rf_n_estimators": 200,
        "lasso_max_iter": 100000,              # v0.3.2: LassoCV iteration cap
        "n_permutations": 100,                 # target-permutation test repeats
        "permutation_importance_repeats": 30,
        "predictive_min_communities": 20,
        "predictive_feature_exclude_prefixes": ["lopez_", "support_", "n_fragments"],
        "pooled_feature_exclude_prefixes": ["lopez_", "support_", "n_fragments"]
    }
}


def load_and_validate_configs():
    """Load and validate all configuration files for script."""
    logger.info("Loading and validating configurations...")
    parser = argparse.ArgumentParser(description="ML complement layer (typology, consensus, lift, CV models)")
    parser.add_argument("--project-dir", required=True)
    args = parser.parse_args()
    if _HAS_SRC:
        return load_project_configs(args.project_dir, "typology_ml",
                                    defaults={(("run_time_config", k)): v for k, v in DEFAULTS["run_time_config"].items()})
    raise RuntimeError("src.data_engineering.project_config not available")

#! <%GTREE 1.6 manage warnings%>
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

#! <%GTREE 2 functions%>

# <%GTREE 2.1 norm consensus / crystallization score%>
def consensus_scores(frag, rc):
    """Mean pairwise TF-IDF cosine similarity of respondents' fragments within
    a community (Bicchieri crystallization); 0 if a single fragment."""
    rows = []
    for comm, grp in frag.groupby("community_code"):
        id_col = "indicator" if "indicator" in grp.columns else "indicator_id"
        sub = grp[grp[id_col].isin(rc["consensus_norm_indicators"])] \
            if rc["consensus_norm_indicators"] else grp
        if len(sub) < 2:
            rows.append({"community_code": comm, "consensus": np.nan, "n": len(sub)})
            continue
        tfidf = TfidfVectorizer().fit_transform(sub["text_fragment"].fillna(""))
        sim = (tfidf @ tfidf.T).toarray()
        n = sim.shape[0]
        mean_pairwise = (sim.sum() - n) / (n * (n - 1))
        rows.append({"community_code": comm, "consensus": mean_pairwise, "n": n})
    return pd.DataFrame(rows)

# <%GTREE 2.2 community typology (clustering; UMAP with PCA fallback)%>
def _cluster_scan(profile, rc):
    """Silhouette-scan k selection over a feature frame (shared by the pooled
    and the gender-split typologies)."""
    from sklearn.metrics import silhouette_score
    k = int(rc["n_typology_clusters"])
    if k <= 0:
        best, k = -1, 2
        for cand in range(2, min(8, len(profile))):
            km = KMeans(n_clusters=cand, n_init=10, random_state=rc["seed"]).fit(profile)
            s = silhouette_score(profile, km.labels_)
            if s > best:
                best, k = s, cand
    return k


def community_typology(profile, codes, rc):
    """Cluster communities on a feature profile; reduce for plotting.
    v0.2.0: takes an explicit feature frame + community codes so the same
    machinery runs on the pooled profile and on the per-gender profiles."""
    k = _cluster_scan(profile, rc)
    km = KMeans(n_clusters=k, n_init=10, random_state=int(rc["seed"])).fit(profile)
    try:
        import umap
        emb = umap.UMAP(random_state=int(rc["seed"])).fit_transform(profile)
        method = "umap"
    except ImportError:
        emb = PCA(n_components=2, random_state=int(rc["seed"])).fit_transform(profile)
        method = "pca"
    out = pd.DataFrame({"community_code": np.asarray(codes),
                        "cluster": km.labels_, "dim1": emb[:, 0], "dim2": emb[:, 1]})
    return out, k, method


def gender_feature_frame(merged, gnd, rc):
    """Numeric per-gender feature columns for one gender: columns carrying
    the gender token either as a suffix (gap_mean_eb_female,
    shrunk_egalitarian_share_female, asp_beyond_female) or as a middle token
    (mediator_female_eb), excluding support/count columns, the pooled
    consensus/flux constructs and the ungrouped per-category ASP shares
    (asp_female_asp_*: the grouped D-C indices asp_beyond/trad/non remain).
    Returns (features, n_columns) with the features NaN-filled upstream."""
    suffix = rc.get("gender_feature_suffixes", {}).get(gnd, f"_{gnd}")
    excl = tuple(rc.get("gender_feature_exclude_prefixes",
                        ["support_", "n_fragments"]))
    token = f"_{gnd}"
    num = merged.select_dtypes(include=[np.number])
    cols = [c for c in num.columns
            if (c.endswith(suffix) or f"{token}_" in c)
            and not c.startswith(excl)]
    feats = num[cols]
    feats = feats.dropna(axis=1, how="all")
    return feats, cols


def gender_typology_agreement(typ_f, typ_m):
    """Adjusted Rand index between the female and male clusterings plus the
    cluster crosstab, on the communities present in both."""
    from sklearn.metrics import adjusted_rand_score
    f = typ_f[typ_f["community_code"].isin(typ_m["community_code"])].sort_values("community_code")
    m = typ_m[typ_m["community_code"].isin(typ_f["community_code"])].sort_values("community_code")
    ari = float(adjusted_rand_score(f["cluster"], m["cluster"]))
    cross = pd.crosstab(f["cluster"], m["cluster"],
                        rownames=["female_cluster"], colnames=["male_cluster"])
    return ari, cross.reset_index()

# <%GTREE 2.3 norm co-occurrence lift network%>
def lift_network(frag, rc):
    """Lift = P(A and B) / (P(A) P(B)) over fragments carrying indicator pairs."""
    id_col = "indicator" if "indicator" in frag.columns else "indicator_id"
    multi = frag.dropna(subset=[id_col])
    pairs = []
    flat = multi[[id_col, "text_fragment"]].copy()
    counts = flat[id_col].value_counts()
    for a, b in combinations(sorted(counts.index), 2):
        co = ((flat[id_col] == a) | (flat[id_col] == b)).sum()
        co_ab = ((flat[id_col] == a) & (flat[id_col] == b)).sum()
        # fragments carry ONE indicator; co-occurrence is at respondent level:
        # joined on provenance below instead when provenance column present.
        pairs.append({"norm_a": a, "norm_b": b, "co_occurrence": co_ab, "count_a": counts[a],
                      "count_b": counts[b]})
    df = pd.DataFrame(pairs)
    # respondent-level co-occurrence when provenance available
    if "provenance" in flat.columns:
        df = cooccur_by_provenance(frag)
    df["lift"] = df["co_occurrence"] / ((df["count_a"] / len(flat)) * (df["count_b"] / len(flat)) * len(flat))
    return df.sort_values("lift", ascending=False)


def cooccur_by_provenance(frag):
    """Indicator co-occurrence within one respondent's fragments (provenance)."""
    id_col = "indicator" if "indicator" in frag.columns else "indicator_id"
    sets = frag.groupby("provenance")[id_col].apply(set)
    counts, pair_counts = {}, {}
    for s in sets:
        for ind in s:
            counts[ind] = counts.get(ind, 0) + 1
        for a, b in combinations(sorted(s), 2):
            pair_counts[(a, b)] = pair_counts.get((a, b), 0) + 1
    n = len(sets)
    return pd.DataFrame(
        [{"norm_a": a, "norm_b": b, "co_occurrence": c,
          "count_a": counts[a], "count_b": counts[b]} for (a, b), c in pair_counts.items()])


# <%GTREE 2.4 descriptive vs injunctive norm gap ("norms in flux")%>
def norms_in_flux(frag, contexts, rc):
    """Compare stance scores on descriptive ('what is') vs injunctive ('what
    should be') contexts per community; positive gap = norms in flux."""
    ctx = contexts.set_index("context_id")["context_type"]
    frag = frag.assign(context_type=frag["context_id"].map(ctx))
    desc = frag[frag["context_type"].isin(rc["descriptive_context_types"])]
    inj = frag[frag["context_type"].isin(rc["injunctive_context_types"])]
    d = desc.groupby("community_code")["stance"].mean().rename("descriptive")
    i = inj.groupby("community_code")["stance"].mean().rename("injunctive")
    out = pd.concat([d, i], axis=1)
    out["norms_in_flux_gap"] = out["descriptive"] - out["injunctive"]
    return out.reset_index()

# <%GTREE 2.5 bootstrap cluster stability (v0.3.0, plan section 5)%>
def cluster_stability(profile, labels, frame_name, rc, rng):
    """Bootstrap cluster stability (Jaccard), Hennig/fpc clusterboot
    convention: B community resamples with replacement refit k-means with
    the same k and seed; each original cluster, RESTRICTED to the communities
    that were drawn in the resample (the fpc convention: undrawn communities
    do not count against the cluster), is matched to its most similar
    resample cluster by the Jaccard coefficient of the member sets (resample
    clusters are identified by the ORIGINAL community indices they contain;
    multiplicity of a redrawn community does not affect set membership). A
    resample 'recovers' a cluster when the best Jaccard >=
    stability_recovery_threshold (fpc convention 0.5); a cluster is called
    stable when its mean Jaccard >= stable_cluster_threshold (0.75).
    Returns (rows, summary) - rows carry frame/cluster/n/mean_jaccard/
    recovery_rate/stable."""
    profile = np.asarray(profile, dtype=float)
    labels = np.asarray(labels)
    k = int(labels.max()) + 1
    B = int(rc.get("n_stability_bootstraps", 100))
    rec_thr = float(rc.get("stability_recovery_threshold", 0.5))
    stable_thr = float(rc.get("stable_cluster_threshold", 0.75))
    n = profile.shape[0]
    jacc = {c: [] for c in range(k)}
    for _ in range(B):
        idx = rng.integers(0, n, n)
        drawn = set(idx.tolist())
        km = KMeans(n_clusters=k, n_init=10,
                    random_state=int(rc["seed"])).fit(profile[idx])
        for c in range(k):
            orig = set(np.flatnonzero(labels == c).tolist())
            orig_res = orig & drawn          # fpc: restrict to the resample
            if not orig_res:
                jacc[c].append(0.0)
                continue
            best = 0.0
            for cb in range(k):
                boot = set(idx[km.labels_ == cb].tolist())
                inter = len(orig_res & boot)
                if inter:
                    best = max(best, inter / len(orig_res | boot))
            jacc[c].append(best)
    rows, per_cluster = [], {}
    for c in range(k):
        vals = np.asarray(jacc[c], dtype=float)
        mean_j = float(vals.mean()) if len(vals) else np.nan
        recovery = float((vals >= rec_thr).mean()) if len(vals) else np.nan
        stable = bool(np.isfinite(mean_j) and mean_j >= stable_thr)
        per_cluster[str(c)] = {"n_communities": int((labels == c).sum()),
                               "mean_jaccard": round(mean_j, 4),
                               "recovery_rate": round(recovery, 4),
                               "stable": stable}
        rows.append({"frame": frame_name, "cluster": c,
                     "n_communities": int((labels == c).sum()),
                     "mean_jaccard": round(mean_j, 4),
                     "recovery_rate": round(recovery, 4),
                     "stable": stable})
    global_mean = float(np.mean([per_cluster[str(c)]["mean_jaccard"]
                                 for c in range(k)])) if k else np.nan
    typology_stable = all(per_cluster[str(c)]["stable"] for c in range(k)) if k else False
    summary = {"frame": frame_name, "k": k, "n_bootstraps": B,
               "global_mean_jaccard": round(global_mean, 4),
               "typology_stable": typology_stable,
               "clusters": per_cluster}
    if not typology_stable:
        logger.warning("[%s] typology NOT stable under bootstrap (plan "
                       "section 5): present the map as visualization only, "
                       "cluster labels do not enter downstream interpretation",
                       frame_name)
    return rows, summary

# <%GTREE 2.6 LOCO lasso/RF predictive models (v0.3.0, plan section 5)%>
def _cv_indices(countries, n, rc):
    """CV fold indices (positional). Leave-one-country-out when countries
    are known for all rows and there are >= 5 of them (config cv_scheme
    'loco', default); otherwise k-fold."""
    scheme = rc.get("cv_scheme", "loco")
    if scheme == "loco" and countries is not None:
        uniq = np.unique(countries.dropna().to_numpy())
        arr = countries.to_numpy()
        if len(uniq) >= 5 and not pd.isna(arr).any():
            return ([(np.flatnonzero(arr != c), np.flatnonzero(arr == c))
                     for c in uniq], "loco")
    k = max(2, min(int(rc.get("cv_folds", 5)), n))
    kf = KFold(n_splits=k, shuffle=True, random_state=int(rc["seed"]))
    return list(kf.split(np.arange(n))), "kfold"


def _make_model(name, rc):
    """Impute(median) -> scale -> estimator pipeline. Imputation lives inside
    the pipeline so each CV training fold learns its own medians (no
    leakage). LassoCV tunes alpha with an inner CV on the training data.
    v0.3.2: lasso_max_iter (default 100000, was sklearn's 1000 - the real
    index profile did not converge at the default cap)."""
    if name == "lasso":
        inner = KFold(n_splits=5, shuffle=True, random_state=int(rc["seed"]))
        est = LassoCV(cv=inner, random_state=int(rc["seed"]),
                      max_iter=int(rc.get("lasso_max_iter", 100000)))
    elif name in ("random_forest", "rf"):
        est = RandomForestRegressor(n_estimators=int(rc.get("rf_n_estimators", 200)),
                                    random_state=int(rc["seed"]))
    else:
        raise ValueError(f"unknown predictive model '{name}' "
                         "(predictive_models: lasso / random_forest)")
    return Pipeline([("impute", SimpleImputer(strategy="median")),
                     ("scale", StandardScaler()),
                     ("model", est)])


# v0.3.2: lasso ConvergenceWarning bookkeeping (see changelog)
_CONVERGENCE_WARNED = {"count": 0}


@contextlib.contextmanager
def _quiet_convergence():
    """Capture ConvergenceWarning raised inside the with-block instead of
    letting it spam the console (the real rerun printed one per lasso
    refit: ~100 permutations x folds). Occurrences are counted and the
    total is logged once per predictive arm, so non-convergence stays
    auditable instead of noisy."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        yield
    _CONVERGENCE_WARNED["count"] += sum(
        1 for w in caught if issubclass(w.category, ConvergenceWarning))


def _cv_oof_predictions(X, y, folds, model_name, rc):
    """Out-of-fold predictions under the given fold structure."""
    oof = np.full(len(y), np.nan)
    with _quiet_convergence():
        for tr, te in folds:
            if len(tr) < 10:
                return None
            pipe = _make_model(model_name, rc)
            pipe.fit(X[tr], y[tr])
            oof[te] = pipe.predict(X[te])
    return oof


def predictive_models(master, rc, rng):
    """Cross-validated lasso AND random forest predicting the configured
    community-level outcomes from the index profile (numeric index columns
    minus predictive_feature_exclude_prefixes; the official lopez_* score
    family is excluded by default so the models cannot learn the target's
    own family; support/count columns excluded). CV: leave-one-country-out
    (fallback k-fold). Metrics: LOCO R2, Spearman(pred, observed), RMSE.
    Significance: target-permutation test (same CV scheme, empirical p).
    Feature evidence: full-sample permutation importance (variable-importance
    evidence, not causal). Returns (metrics_df, importance_df, summary)."""
    outcomes = list(rc.get("predictive_outcomes", []))
    excl = tuple(rc.get("predictive_feature_exclude_prefixes",
                        ["lopez_", "support_", "n_fragments"]))
    model_names = [m if m != "rf" else "random_forest"
                   for m in rc.get("predictive_models", ["lasso"])]
    n_perm = int(rc.get("n_permutations", 100))
    pi_repeats = int(rc.get("permutation_importance_repeats", 30))
    min_comm = int(rc.get("predictive_min_communities", 20))
    num = master.select_dtypes(include=[np.number])
    metrics, importances, summary = [], [], {}
    for ycol in outcomes:
        if ycol not in master.columns:
            logger.warning("predictive outcome '%s' not in the analysis "
                           "table -> skipped", ycol)
            continue
        keep = master[ycol].notna().to_numpy()
        d = master[keep].reset_index(drop=True)
        if len(d) < min_comm:
            logger.warning("predictive outcome '%s': %d complete communities "
                           "< %d -> skipped", ycol, len(d), min_comm)
            continue
        X_all = num.drop(columns=[c for c in num.columns
                                  if c == ycol or c.startswith(excl)],
                         errors="ignore")
        X = X_all[keep].reset_index(drop=True)
        X = X.dropna(axis=1, how="all")
        y = d[ycol].astype(float).to_numpy()
        countries = d["country"] if "country" in d.columns else None
        folds, scheme = _cv_indices(countries, len(d), rc)
        feats = list(X.columns)
        if len(feats) < 5:
            logger.warning("predictive outcome '%s': only %d usable feature "
                           "columns (min 5) -> skipped", ycol, len(feats))
            continue
        Xa = X.to_numpy(dtype=float)
        logger.info("predictive arm '%s': %d communities, %d features, "
                    "cv scheme %s (%d folds)", ycol, len(d), len(feats),
                    scheme, len(folds))
        n_conv_before = _CONVERGENCE_WARNED["count"]
        summary[ycol] = {"n_communities": len(d), "n_features": len(feats),
                          "cv_scheme": scheme, "n_folds": len(folds),
                          "models": {}}
        for mname in model_names:
            oof = _cv_oof_predictions(Xa, y, folds, mname, rc)
            if oof is None:
                logger.warning("predictive '%s'/%s: a training fold had "
                               "< 10 communities -> model skipped", ycol, mname)
                continue
            obs_r2 = float(r2_score(y, oof))
            sr = spearmanr(oof, y)
            rho = float(getattr(sr, "statistic", sr[0]))
            rmse = float(np.sqrt(np.mean((oof - y) ** 2)))
            # target-permutation test: same CV scheme, features fixed
            perm_ge = 0
            for _ in range(n_perm):
                yp = rng.permutation(y)
                oof_p = _cv_oof_predictions(Xa, yp, folds, mname, rc)
                if oof_p is None:
                    continue
                if r2_score(yp, oof_p) >= obs_r2:
                    perm_ge += 1
            p_perm = (1 + perm_ge) / (n_perm + 1)
            metrics.append({"outcome": ycol, "model": mname,
                            "cv_scheme": scheme, "n": len(d),
                            "n_features": len(feats),
                            "cv_r2": round(obs_r2, 4),
                            "cv_spearman": round(rho, 4),
                            "cv_rmse": round(rmse, 4),
                            "permutation_p": round(p_perm, 4),
                            "permutation_repeats": n_perm})
            summary[ycol]["models"][mname] = {"cv_r2": round(obs_r2, 4),
                                              "cv_spearman": round(rho, 4),
                                              "permutation_p": round(p_perm, 4)}
            # full-sample fit for permutation importance
            pipe_full = _make_model(mname, rc)
            with _quiet_convergence():
                pipe_full.fit(Xa, y)
                pi = permutation_importance(pipe_full, Xa, y, scoring="r2",
                                            n_repeats=pi_repeats,
                                            random_state=int(rc["seed"]))
            for fname, imp, sd in zip(feats, pi.importances_mean,
                                      pi.importances_std):
                importances.append({"outcome": ycol, "model": mname,
                                    "feature": fname,
                                    "perm_importance_mean": round(float(imp), 6),
                                    "perm_importance_std": round(float(sd), 6)})
            logger.info("predictive '%s'/%s: cv_r2=%.3f, spearman=%.3f, "
                        "permutation p=%.4f", ycol, mname, obs_r2, rho, p_perm)
        # v0.3.2: audit residual non-convergence instead of console spam
        n_conv = _CONVERGENCE_WARNED["count"] - n_conv_before
        summary[ycol]["convergence_warnings"] = n_conv
        summary[ycol]["lasso_max_iter"] = int(rc.get("lasso_max_iter", 100000))
        if n_conv:
            logger.warning("predictive arm '%s': %d lasso fit(s) still "
                           "reported non-convergence at max_iter=%d; the "
                           "affected estimates are approximate (recorded in "
                           "the report json)", ycol, n_conv,
                           int(rc.get("lasso_max_iter", 100000)))
    return pd.DataFrame(metrics), pd.DataFrame(importances), summary


#! <%GTREE 3 main%>
def main(configs):
    """Main: run 2.1-2.6 and write all outputs."""
    logger.info("running main method...")
    rc = configs["run_time_config"]
    outdir = Path((configs["project_dir"] / configs["directories"]["output_subdir"]))
    outdir.mkdir(parents=True, exist_ok=True)
    step_a_dir = Path(configs["paths"]["step_a_output_dir"])
    variant = rc.get("coverage_variant", "conservative")
    rng = np.random.default_rng(int(rc["seed"]))
    frag = pd.read_csv(step_a_dir / f"fragment_scores_{variant}.csv")
    master = pd.read_csv(step_a_dir / f"community_analysis_{variant}.csv")
    # [CONFIRM] provenance column present on fragment_scores (Step A forwards it)

    consensus_scores(frag, rc).to_csv(outdir / "consensus_scores.csv", index=False)
    # v0.3.1: exclude the official lopez_* validation scores and support
    # counts from the pooled clustering profile (see changelog):
    # v0.1.x-v0.3.0 clustered on all numeric master columns, so the
    # pooled map partially clustered on the official climate and the
    # country-id constant lopez_official_country.
    pooled_excl = tuple(rc.get("pooled_feature_exclude_prefixes",
                               ["lopez_", "support_", "n_fragments"]))
    num_cols = master.select_dtypes(include=[np.number])
    keep = [c for c in num_cols.columns if not c.startswith(pooled_excl)]
    profile = num_cols.loc[:, keep].fillna(0)
    logger.info("pooled typology profile: %d of %d numeric columns kept "
                "(excluded prefixes: %s)", len(keep),
                num_cols.shape[1], ", ".join(pooled_excl))
    typ, k, method = community_typology(profile, master["community_code"].values, rc)
    typ.to_csv(outdir / "community_typology.csv", index=False)
    lift_network(frag, rc).to_csv(outdir / "lift_network_edges.csv", index=False)
    ctx_path = configs["paths"].get("indicator_context")
    if ctx_path and Path(ctx_path).exists():
        contexts = pd.read_csv(ctx_path)
        norms_in_flux(frag, contexts, rc).to_csv(outdir / "norms_in_flux.csv", index=False)
    else:
        logger.warning("indicator_context file not found -> norms_in_flux skipped")

    # v0.3.0: bootstrap cluster stability (pooled frame first; gender frames below)
    stability_rows, stability_summary = [], {}
    rows, summary = cluster_stability(profile.to_numpy(), typ["cluster"].to_numpy(),
                                      "pooled", rc, rng)
    stability_rows += rows
    stability_summary["pooled"] = summary

    # v0.3.0: predictive arm (LOCO lasso/RF from the index profile)
    predictive_report = {}
    if rc.get("predictive_outcomes"):
        metrics_df, imp_df, predictive_report = predictive_models(master, rc, rng)
        metrics_df.to_csv(outdir / "predictive_model_metrics.csv", index=False)
        imp_df.to_csv(outdir / "predictive_feature_importance.csv", index=False)

    # v0.2.0 gender-split typology on the per-gender index columns
    gender_report = {"gender_split_typology": False}
    if rc.get("gender_split_typology", False):
        memo_path = configs["paths"].get("memo_indices_master")
        merged = master
        if memo_path and Path(memo_path).exists():
            memo = pd.read_csv(memo_path)
            merged = master.merge(memo.drop(columns=["country"], errors="ignore"),
                                 on="community_code", how="left")
        else:
            logger.warning("memo_indices_master not configured or missing -> "
                           "gender-split typology uses only the Step A "
                           "per-gender columns")
        gender_report["gender_split_typology"] = True
        typs = {}
        for gnd in rc.get("gender_values", ["female", "male"]):
            feats, cols = gender_feature_frame(merged, gnd, rc)
            n_feat = len(cols)
            min_feat = int(rc.get("min_gender_features", 4))
            min_comm = int(rc.get("min_gender_communities", 10))
            if n_feat < min_feat or len(feats) < min_comm:
                logger.warning("gender typology '%s' skipped: %d feature "
                               "columns (min %d), %d communities (min %d)",
                               gnd, n_feat, min_feat, len(feats), min_comm)
                gender_report[f"{gnd}"] = {"n_features": n_feat,
                                           "n_communities": int(len(feats)),
                                           "status": "skipped"}
                continue
            g_prof = feats.fillna(0)
            g_typ, g_k, g_method = community_typology(
                g_prof, merged["community_code"].values, rc)
            g_typ.to_csv(outdir / f"community_typology_{gnd}.csv", index=False)
            typs[gnd] = g_typ
            gender_report[f"{gnd}"] = {"n_features": n_feat, "n_clusters": g_k,
                                       "reduction_method": g_method,
                                       "n_communities": int(len(g_typ)),
                                       "status": "ok"}
            logger.info("gender typology '%s': %d communities, %d features, "
                        "%d clusters (%s)", gnd, len(g_typ), n_feat, g_k, g_method)
            rows, summary = cluster_stability(g_prof.to_numpy(),
                                              g_typ["cluster"].to_numpy(),
                                              gnd, rc, rng)
            stability_rows += rows
            stability_summary[gnd] = summary
        if "female" in typs and "male" in typs:
            ari, cross = gender_typology_agreement(typs["female"], typs["male"])
            cross.to_csv(outdir / "typology_gender_agreement.csv", index=False)
            gender_report["adjusted_rand_index"] = ari
            logger.info("gender-split typology agreement: adjusted Rand "
                        "index = %.3f", ari)
    if stability_rows:
        pd.DataFrame(stability_rows).to_csv(
            outdir / "typology_cluster_stability.csv", index=False)
    with open(outdir / "typology_ml_report.json", "w", encoding="utf-8") as fh:
        json.dump({"n_clusters": k, "reduction_method": method,
                   "cluster_stability": stability_summary,
                   "predictive_models": predictive_report,
                   **gender_report,
                   "configs_used": {"generic": str(configs["generic_config_file"]),
                                    "specific_config": str(configs["specific_config_file"])}}, fh, indent=2, default=str)
    logger.info("typology_ml done -> %s", outdir)


if __name__ == "__main__":
    configs = load_and_validate_configs()
    main(configs)
    if _HAS_SRC:
        log_run_completion(configs["project_dir"], "typology_ml",
                           Path({"generic": str(configs["generic_config_file"]), "specific_config": str(configs["specific_config_file"])}["specific_config"]).name)

#============================   End Of File   ================================
