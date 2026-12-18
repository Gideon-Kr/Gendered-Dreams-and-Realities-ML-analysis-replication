#<%REGION File header%>
#=============================================================================
# File      : master_table.py
# Author    : Gideon Kruseman (info@gkruseman.nl)
# Version   : 0.4.1
# Date      : 2026-11-30
# Change log:
#        Date     : 2026-11-30
#        Version  : 0.4.1
#        Author   : Gideon Kruseman / Vibe
#        Changes  : H2 metric fix from the real-run adequacy review:
#                    asp_alignment was 1.0 in ALL communities by
#                    construction. The v0.4.0 overlap computation compared
#                    the female key set against the male key set
#                    (asp_female_asp_* vs asp_male_asp_*), so min() always
#                    saw a zero on one side and the proportional overlap
#                    was 0 everywhere -> constant 1.0 -> H2 untestable
#                    (hypothesis_tests wrote an empty result row). Keys are
#                    now reduced to the bare canonical category code
#                    (asp_non, asp_trad, ...) so each category's female and
#                    male shares are actually compared; and when either
#                    gender has no finite ASP shares in a community the
#                    alignment is undefined (NaN) instead of 1, so
#                    floor-unmet communities no longer masquerade as
#                    perfectly misaligned. All other columns are unchanged
#                    (rerun of master_table + hypothesis_tests suffices).
#        Date     : 2026-11-30
#        Version  : 0.4.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : Alignment with the GDR draft paper (2026-11-30) and
#                    analysis plan amendment v2.0.1:
#                    (1) external gender climate adopted: joins
#                    lopez_official_scores.csv on community_code and adds
#                    lopez_gender_climate / lopez_opportunity /
#                    lopez_connectivity (+ validity correlation vs
#                    climate_eb in the run report); climate_eb is retained
#                    as the internal robustness measure.
#                    (2) gate D-C closed: occupational aspirations are
#                    mapped to canonical category codes (asp_category_map)
#                    and aggregated to asp_beyond_/asp_traditional_/
#                    asp_non_<gender> shares. Fixes the latent 40-char
#                    key collision between ASP categories ii) and iii)
#                    that also distorted asp_alignment.
#                    (3) country and region columns added to the community
#                    analysis table (region via region_mapping), so country
#                    fixed effects and the region-ordered descriptives
#                    actually engage downstream.
#                    (4) gap_any_arm2_* (any-gap likelihood, H3 clause
#                    "less likely") surfaced alongside gap_mean_eb_*
#                    (severity, clause "less wide").
#                    (5) DEFAULTS aligned with the amended plan: nuancing
#                    weight 0.5 (§1a), "no discrepancy": 0.0 gap label;
#                    asp_alignment no longer propagates NaN shares.
#        Date     : 2026-11-29
#        Version  : 0.3.0 (analysis plan v2.0.0): per-gender support floor,
#                   evidence-type sensitivity arm, indicator reliability layer
#        Date     : 2026-11-29
#        Version  : 0.2.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : adapted to GDR_Analysis_20261129 flat inference results
#                   schema; conservative/inclusive coverage variants;
#                   survey mode (indicator x classification vocabulary dump)
#        Date     : 2026-11-25
#        Version  : 0.1.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : initial draft, analysis layer Step A (community master table)
"""
Analysis layer Step A: build the community x indicator master table from the
classification pipeline's flat inference results. Two coverage variants
(conservative = primary, inclusive = robustness), two aggregation arms (binary
thresholded counts; probability-weighted soft counts with empirical-Bayes
shrinkage), survey mode for the indicator/classification vocabulary. The
community analysis table additionally joins the official Lopez & Frelat (2022)
scores (gender climate = adopted x; opportunity/connectivity = context
controls) and derives the gate D-C aspiration groupings (beyond-traditional,
traditional, none).
"""
#        Remarks   :
"""
(no remarks yet)
"""

#! <%GTREE 0 Documentation%>
#! <%GTREE 0.1 purpose%>
# Turn classified text fragments (flat inference results of the 3-step ML
# pipeline) into community-level indicator variables (master tables) for the
# gender climate analysis plan (H1-H6, memo canvas "analysis-methods-memo"),
# plus the support/vocabulary tables that feed the low-support indicator
# combination decision (gate D-B).
#
# Coverage variants (decision Gideon 2026-11-29):
#   conservative -> primary analyses whose claims rest on individually
#                   reliable classifications
#   inclusive   -> exploration + robustness to the coverage choice;
#                   findings appearing only in the inclusive set are
#                   hypotheses needing verification on the rescued records.
# Both variants are always processed; outputs carry a _<variant> suffix.
#
# External scores (v0.4.0, draft-paper alignment):
#   gender climate x in H1-H6 is the official Lopez & Frelat (2022) score
#   (lopez_gender_climate); the text-based climate_eb stays in the table as
#   the internal robustness measure and their correlation is reported.

#! <%GTREE 0.2 requirements%>
# Python 3.10+; pandas, numpy. Flat CSV input (multiline-quoting aware via
# pandas read_csv, engine default).

#! <%GTREE 0.3 datainput%>
#! <%GTREE 0.3.1 Configuration Files%>
# <project_dir>/config/master_table_config.json           (generic, two-level)
# <project_dir>/config/specific_config/master_table_specific.json (specific)

#! <%GTREE 0.3.2 Data files%>
# paths.inference_results : {"conservative": ..., "inclusive": ...} flat
#   inference results CSVs (fields: text_fragment, text_type, context_id,
#   context_type, context_text, module, predicted_indicator,
#   indicator_probability, predicted_evidence_type, evidence_type_probability,
#   predicted_classification, classification_probability, country, gender,
#   interview_type, age_group, community_code, provenance, row, source)
# paths.lopez_official_scores (optional): official Lopez & Frelat (2022)
#   PC scores per community (community_code, gender_climate, opportunity,
#   connectivity, country, region)
# file_names.community_metadata : community context file (CSV) if available

#! <%GTREE 0.4 output%>
# <output_subdir>/master_table_<variant>.csv       community x gender, both arms
# <output_subdir>/support_table_<variant>.csv     indicator x community x gender counts
# <output_subdir>/fragment_scores_<variant>.csv   fragment-level audit (provenance)
# <output_subdir>/vocabulary_<variant>.csv        indicator x classification x counts (survey)
# <output_subdir>/low_support_review_<variant>.csv  indicators under the fragment floor
# <output_subdir>/community_analysis_<variant>.csv  one row per community: derived
#     indices + country/region + lopez_gender_climate/opportunity/connectivity +
#     asp_beyond_/asp_traditional_/asp_non_<gender> (gate D-C grouping)
# <output_subdir>/data_dictionary.md              variable definitions
# <output_subdir>/master_table_report.json        run summary incl. config paths used

#! <%GTREE 0.5 code structure%>
# 1.5 load configs -> 2.1 load flat results per variant -> 2.2 stance scoring
# (prefix auto-detect + config overrides) -> 2.3 aggregation arms -> 2.4 EB
# shrinkage -> 2.5 Lopez join + region mapping -> 2.6 gender-difference and
# gate D-C outcomes -> 3 main loops variants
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

# <%GTREE 1.2 Setup Python path%>
# scripts live in <repo>/scripts, reusable modules in <repo>/src
repo_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo_root))

# <%GTREE 1.3 import local components%>
try:
    from src.data_engineering.project_config import load_project_configs
    from src.data_engineering.logbook import log_run_completion
    _HAS_SRC = True
except ImportError:
    _HAS_SRC = False

# <%GTREE 1.4 set-up logging%>
# <%GTREE 1.4.1 Import and configure logging%>
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

# <%GTREE 1.5 load configuration%>
DEFAULTS = {
    "required": {
        "paths": ["inference_results"],
        "directories": ["output_subdir"],
    },
    "run_time_config": {
        "coverage_variants": ["conservative", "inclusive"],
        "survey_only": False,           # True: dump vocabulary + support only, skip master table
        "minimum_fragment_floor": 10,   # gate D-B proposal; sensitivity 5/10/15
        "minimum_gender_support": 5,    # per-gender floor for paired gender comparisons (plan v2 §1)
        "evidence_type_arm": True,       # plan v2 §1a: direct_evidence-only sensitivity arm
        "reliability_f1_threshold": 0.70,  # plan v2 §0a: low-reliability flag threshold
        "nuancing_weight": 0.5,          # plan v2.0.1 §1a (amended 2026-11-30); sensitivity 0
        "eb_prior_grouping": "country", # EB shrinkage target: country mean
        "gap_classifiers": {"no gap": 0.0, "no discrepancy": 0.0, "small gap": 1.0, "wide gap": 2.0},
        "restrictive_prefixes": ["confirming"],
        "egalitarian_prefixes": ["opposing"],
        "nuancing_prefixes": ["nuancing"],
        "gender_equality_prefixes": {"in favour": 1.0, "not in favour": -1.0},
        "indicator_family_rules": {
            "norms": "perceptions of gender norms",
            "gap": "aspiration-attainment gap",
            "aspirations": "occupational aspirations",
            "gender_equality": "gender equality"
        },
        "indicator_overrides": {},      # indicator substring -> family override
        "classification_overrides": {}, # classification substring -> stance override
        "low_confidence_downweight": None,
        # --- gate D-C aspiration grouping (draft 2026-11-30; plan v2.0.1) ---
        "asp_category_map": {            # classification substring -> canonical code
            "not having aspirations": "asp_non",
            "traditional agriculture": "asp_trad",
            "modern agriculture": "asp_mod",
            "blue- or white-collar": "asp_col",
            "business owner": "asp_buss",
            "unspecified domain": "asp_unsp"
        },
        "beyond_asp_categories": ["asp_mod", "asp_col", "asp_buss", "asp_unsp"],
        "traditional_asp_categories": ["asp_trad"],
        "no_asp_categories": ["asp_non"],
        # --- region mapping for the region-ordered descriptives (draft §4.4) ---
        "region_mapping": {
            "South Asia": ["Bangladesh", "India", "Nepal", "Pakistan"],
            "Central Asia": ["Uzbekistan"],
            "North Africa": ["Morocco"],
            "West Africa": ["Nigeria"],
            "East and Southern Africa": ["Ethiopia", "Malawi", "Tanzania", "Zimbabwe"]
        }
    },
}


def load_and_validate_configs():
    """
    Load and validate all configuration files for script.
    Returns a dictionary of resolved paths and configs.
    """
    logger.info("Loading and validating configurations...")
    parser = argparse.ArgumentParser(description="Build community master table (analysis layer Step A)")
    parser.add_argument("--project-dir", required=True)
    args = parser.parse_args()
    if _HAS_SRC:
        return load_project_configs(args.project_dir, "master_table",
                                    defaults={(("run_time_config", k)): v for k, v in DEFAULTS["run_time_config"].items()})
    raise RuntimeError("src.data_engineering.project_config not available; "
                       "run inside the QDP repo/scripts layout")

#! <%GTREE 1.6 manage warnings%>
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

#! <%GTREE 2 functions%>

# <%GTREE 2.1 load flat inference results%>
def load_inference_records(path):
    """Load one flat inference results CSV (multiline-safe)."""
    df = pd.read_csv(path)
    needed = ["text_fragment", "context_id", "context_type", "predicted_indicator",
              "indicator_probability", "predicted_evidence_type",
              "predicted_classification", "classification_probability",
              "country", "gender", "community_code", "provenance"]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise KeyError(f"{path}: missing columns {missing}; available: {list(df.columns)}")
    df = df.rename(columns={"predicted_indicator": "indicator",
                            "predicted_classification": "classification"})
    df["indicator_probability"] = pd.to_numeric(df["indicator_probability"], errors="coerce")
    df["classification_probability"] = pd.to_numeric(df["classification_probability"], errors="coerce")
    return df


# <%GTREE 2.2 fragment stance scoring (prefix auto-detect + overrides)%>
def family_of(indicator, rc):
    """Map indicator description to family (norms/gap/aspirations/gender_equality)."""
    ind = str(indicator).lower()
    for override_key, fam in rc.get("indicator_overrides", {}).items():
        if override_key.lower() in ind:
            return fam
    for fam, key in rc.get("indicator_family_rules", {}).items():
        if key.lower() in ind:
            return fam
    return "other"


def stance_score(row, rc):
    """Return (stance, family) for a fragment given its classification text."""
    cls = str(row["classification"]).lower()
    fam = family_of(row["indicator"], rc)
    for key, val in rc.get("classification_overrides", {}).items():
        if key.lower() in cls:
            return float(val), fam
    if fam == "gap":
        for key, val in rc["gap_classifiers"].items():
            if key.lower() in cls:
                return float(val), fam
    if fam == "gender_equality":
        for key, val in rc["gender_equality_prefixes"].items():
            if key.lower() in cls:
                return float(val), fam
    if fam == "norms":
        for key in rc["restrictive_prefixes"]:
            if cls.startswith(key.lower()) or key.lower() in cls:
                return 1.0, fam
        for key in rc["egalitarian_prefixes"]:
            if cls.startswith(key.lower()) or key.lower() in cls:
                return -1.0, fam
        for key in rc["nuancing_prefixes"]:
            if key.lower() in cls:
                return float(rc["nuancing_weight"]), fam
    return np.nan, fam


def score_fragments(df, rc):
    """Assign fragment-level stance and both arm weights."""
    out = df.copy()
    scores = out.apply(lambda r: stance_score(r, rc), axis=1)
    out["stance"] = [s for s, _ in scores]
    out["family"] = [f for _, f in scores]
    out["arm1_weight"] = 1.0
    out["arm2_weight"] = out["indicator_probability"].fillna(0.0)
    if rc.get("low_confidence_downweight") is not None and "source" in out.columns:
        pass  # coverage variants already encode the confidence policy
    unmatched = out[out["stance"].isna() & out["family"].isin(["norms", "gap", "gender_equality"])]
    if len(unmatched):
        logger.warning("%d fragments in scored families without a matched "
                       "classification (check prefixes/config overrides)", len(unmatched))
    return out


# <%GTREE 2.3 vocabulary and support tables (survey + gate D-B input)%>
def vocabulary_tables(frag):
    """Indicator x classification x family counts + per-community support."""
    vocab = (frag.groupby(["indicator", "classification", "family"])
                 .agg(n=("text_fragment", "size"),
                      mean_indicator_probability=("indicator_probability", "mean"),
                      mean_classification_probability=("classification_probability", "mean"),
                      n_communities=("community_code", "nunique"))
                 .reset_index().sort_values(["family", "n"], ascending=[True, False]))
    support = (frag.groupby(["indicator", "family", "community_code", "gender"])
                  .agg(n_fragments=("text_fragment", "size")).reset_index())
    support["n_both_genders"] = support.groupby(["indicator", "community_code"])["n_fragments"].transform("sum")
    return vocab, support


# <%GTREE 2.4 aggregation to community-gender cells (both arms)%>
def aggregate(frag):
    """Aggregate fragment scores to community x gender x indicator, both arms."""
    frag = frag[frag["stance"].notna() | frag["family"].eq("aspirations")]
    rows = []
    for (comm, gnd, ind, fam, cls), grp in frag.groupby(
            ["community_code", "gender", "indicator", "family", "classification"]):
        w1 = float(grp["arm1_weight"].sum())
        w2 = float(grp["arm2_weight"].sum())
        row = {"community_code": comm, "gender": gnd, "indicator": ind,
               "family": fam, "classification": cls,
               "n_fragments": len(grp), "support_arm1": w1, "support_arm2": w2}
        for arm, wcol in (("arm1", "arm1_weight"), ("arm2", "arm2_weight")):
            w = grp[wcol].to_numpy(dtype=float)
            if fam == "gap":
                s = grp["stance"].to_numpy(dtype=float)
                row[f"gap_mean_{arm}"] = float((w * s).sum() / w.sum()) if w.sum() else np.nan
                row[f"gap_any_{arm}"] = float(w[s > 0].sum() / w.sum()) if w.sum() else np.nan
                row[f"gap_wide_{arm}"] = float(w[s >= 2].sum() / w.sum()) if w.sum() else np.nan
            elif fam in ("norms", "gender_equality"):
                s = grp["stance"].to_numpy(dtype=float)
                row[f"norm_stance_{arm}"] = float((w * s).sum() / w.sum()) if w.sum() else np.nan
            elif fam == "aspirations":
                row[f"asp_support_{arm}"] = float(w.sum()) if w.sum() else 0.0
        rows.append(row)
    return pd.DataFrame(rows)


# <%GTREE 2.5 empirical-Bayes shrinkage toward country mean%>
def shrink_cells(cells, frag, rc):
    """Shrink each community-gender family score toward its country mean,
    strength proportional to support (memo Section 2.1 Arm 2)."""
    prior_group = rc.get("eb_prior_grouping", "country")
    country_map = frag.drop_duplicates("community_code").set_index("community_code")[prior_group]
    cells[prior_group] = cells["community_code"].map(country_map)
    score_cols = [c for c in cells.columns if c.endswith("_arm2")]
    for col in score_cols:
        eb_col = col.replace("_arm2", "_eb")
        w_col = eb_col + "_weight"
        cells[eb_col] = np.nan
        cells[w_col] = np.nan
        for (grp_key,), grp in cells.groupby([prior_group]):
            x = grp[col].to_numpy(dtype=float)
            n = grp["support_arm2"].to_numpy(dtype=float)
            ok = np.isfinite(x)
            if ok.sum() < 2:
                cells.loc[grp.index[ok], eb_col] = x[ok]
                cells.loc[grp.index[ok], w_col] = 1.0
                continue
            mu = float(np.mean(x[ok]))
            var = float(np.var(x[ok], ddof=1))
            if var <= 1e-12:
                cells.loc[grp.index[ok], eb_col] = x[ok]
                cells.loc[grp.index[ok], w_col] = 1.0
                continue
            w = n[ok] / (n[ok] + (var / max(n.mean(), 1.0)))
            cells.loc[grp.index[ok], eb_col] = w * x[ok] + (1 - w) * mu
            cells.loc[grp.index[ok], w_col] = w
    return cells


# <%GTREE 2.6 master table per variant (pivot + gender-difference outcomes)%>
def build_master(cells):
    """Pivot cells to a community x gender master table; add aggregate rows."""
    value_cols = [c for c in cells.columns
                 if c not in ("community_code", "gender", "indicator", "family",
                              "classification", "country")
                 and pd.api.types.is_numeric_dtype(cells[c])]
    master = cells.pivot_table(index=["community_code", "gender"],
                               columns=["family", "indicator"], values=value_cols,
                               dropna=False)
    master.columns = ["|".join(str(p) for p in tup) for tup in master.columns]
    return master.reset_index()


# <%GTREE 2.7 gate D-C aspiration category coding%>
def asp_category_code(cls, rc):
    """Canonical ASP category code for a classification text (draft Annex 4:
    ASP_NON/ASP_TRAD/ASP_MOD/ASP_COL/ASP_BUSS/ASP_UNSP); falls back to a
    truncated key for unmapped categories (kept visible in the output)."""
    cls_l = str(cls).strip().lower()
    for sub, code in rc.get("asp_category_map", {}).items():
        if sub.lower() in cls_l:
            return code
    return "cat_" + cls_l[:30].replace(" ", "_")


# <%GTREE 2.8 community-level analysis table (derived indices, H1-H6 inputs)%>
def build_analysis_table(cells, rc, frag):
    """
    Derive the community-level analysis table (one row per community) with the
    constructs of the gender climate analysis plan (memo Sections 2.3-2.5):
      climate_eb            : mean norm_stance_eb over norms + gender_equality
                              families (internal robustness measure; the
                              adopted gender climate x is lopez_gender_climate)
      mediator_female/male  : mean norm_stance_eb within gender (perceived norms)
      gap_mean_eb_*         : gap severity 0/1/2 within gender (H3 "less wide")
      gap_any_arm2_*        : any-gap likelihood within gender (H3 "less likely")
      asp_<code>_<gender>   : ASP category shares (canonical gate D-C codes)
      asp_beyond_<gender>   : H1 outcome, share of ASP_MOD+COL+BUSS+UNSP among
                              aspiration fragments (ASP_NON excluded from the
                              denominator, reported separately in asp_non_*)
      asp_alignment         : H2 outcome, 1 - proportional overlap of female/male
                              ASP share distributions (lower = more aligned);
                              v0.4.1: category-matched overlap (was constant
                              1.0 in v0.4.0), NaN when either gender has no
                              finite ASP shares
      gap_gender_difference : H4 outcome, female - male gap_mean_eb
      country / region      : from the flat results + region_mapping
    """
    def _mean_family(df, fams, col):
        sub = df[df["family"].isin(fams)]
        if sub.empty:
            return np.nan
        return float(sub.groupby("indicator")[col].mean().mean())

    country_map = frag.drop_duplicates("community_code").set_index("community_code")["country"]
    inv_region = {c.lower(): reg for reg, cs in rc.get("region_mapping", {}).items()
                  for c in cs}

    rows = []
    for comm, grp in cells.groupby("community_code"):
        row = {"community_code": comm}
        row["country"] = country_map.get(comm, np.nan)
        row["region"] = inv_region.get(str(row["country"]).lower(), np.nan)
        row["climate_eb"] = _mean_family(grp, ["norms", "gender_equality"], "norm_stance_eb")
        row["climate_arm2"] = _mean_family(grp, ["norms", "gender_equality"], "norm_stance_arm2")
        for gnd in ("female", "male"):
            g = grp[grp["gender"] == gnd]
            g_support = float(g[g["family"].isin(["norms", "gender_equality", "gap", "aspirations"])]["n_fragments"].sum())
            row[f"support_{gnd}"] = g_support
            meets_floor = g_support >= float(rc.get("minimum_gender_support", 5))
            row[f"mediator_{gnd}_eb"] = _mean_family(g, ["norms", "gender_equality"], "norm_stance_eb") if meets_floor else np.nan
            row[f"mediator_{gnd}_arm2"] = _mean_family(g, ["norms", "gender_equality"], "norm_stance_arm2")
            for gap_col in ("gap_mean_eb", "gap_mean_arm2", "gap_any_arm2", "gap_wide_arm2", "gap_any_eb"):
                if gap_col == "gap_any_eb" and gap_col not in grp.columns:
                    continue
                sub = g[g["family"] == "gap"]
                row[f"{gap_col}_{gnd}"] = (float(sub[gap_col].mean())
                                           if len(sub) and meets_floor else np.nan)
            asp = g[g["family"] == "aspirations"]
            asp_total = float(asp["asp_support_arm2"].sum())
            shares = {}
            for cls, sub in asp.groupby("classification"):
                code = asp_category_code(cls, rc)
                shares[code] = shares.get(code, 0.0) + (
                    float(sub["asp_support_arm2"].sum()) if asp_total > 0 and meets_floor else 0.0)
            for code, share in shares.items():
                row[f"asp_{gnd}_{code}"] = (share / asp_total
                                            if asp_total > 0 and meets_floor else np.nan)
            for name, codes in (("beyond", rc.get("beyond_asp_categories", [])),
                                ("traditional", rc.get("traditional_asp_categories", [])),
                                ("non", rc.get("no_asp_categories", []))):
                row[f"asp_{name}_{gnd}"] = (
                    float(sum(shares[c] for c in codes if c in shares) / asp_total)
                    if asp_total > 0 and meets_floor else np.nan)
        f = {k[len("asp_female_"):]: v for k, v in row.items()
             if k.startswith("asp_female_asp_") or k.startswith("asp_female_cat_")}
        m = {k[len("asp_male_"):]: v for k, v in row.items()
             if k.startswith("asp_male_asp_") or k.startswith("asp_male_cat_")}
        keys = sorted(set(f) | set(m))
        if keys:
            # v0.4.1: category-matched overlap. The v0.4.0 code compared the
            # female key set against the male key set (asp_female_asp_* vs
            # asp_male_asp_*), so min() always saw a zero on one side and the
            # overlap was 0 in every community -> asp_alignment was a
            # constant 1.0 and H2 was untestable. Keys are now reduced to
            # the bare canonical category code (asp_non, asp_trad, ...) so
            # each category's female and male share are actually compared;
            # when either gender has no finite ASP shares the alignment is
            # undefined (NaN), not 1.
            f_ok = any(np.isfinite(v) for v in f.values())
            m_ok = any(np.isfinite(v) for v in m.values())
            if f_ok and m_ok:
                overlap = sum(
                    min(np.nan_to_num(f.get(k, 0.0), nan=0.0),
                        np.nan_to_num(m.get(k, 0.0), nan=0.0)) for k in keys)
                row["asp_alignment"] = 1 - overlap
            else:
                row["asp_alignment"] = np.nan
        row["gap_gender_difference"] = (row.get("gap_mean_eb_female", np.nan)
                                        - row.get("gap_mean_eb_male", np.nan))
        row["gender_floor_met"] = bool(np.isfinite(row.get("gap_mean_eb_female", np.nan))
                                       and np.isfinite(row.get("gap_mean_eb_male", np.nan)))
        rows.append(row)
    return pd.DataFrame(rows)


# <%GTREE 2.9 join external Lopez & Frelat scores (adopted x + context controls)%>
def join_lopez_scores(analysis, lopez):
    """Left-join the official Lopez & Frelat (2022) PC scores on community_code
    and report match diagnostics. Columns added: lopez_gender_climate,
    lopez_opportunity, lopez_connectivity (plus lopez_official_country)."""
    if lopez is None or lopez.empty:
        return analysis, {"n_matched": 0, "n_unmatched": int(len(analysis))}
    scores = lopez.rename(columns={"gender_climate": "lopez_gender_climate",
                                    "opportunity": "lopez_opportunity",
                                    "connectivity": "lopez_connectivity",
                                    "country": "lopez_official_country"})[
        ["community_code", "lopez_gender_climate", "lopez_opportunity",
         "lopez_connectivity", "lopez_official_country"]]
    merged = analysis.merge(scores, on="community_code", how="left")
    unmatched = merged["lopez_gender_climate"].isna().sum()
    if unmatched:
        missing = merged.loc[merged["lopez_gender_climate"].isna(), "community_code"].tolist()
        logger.warning("Lopez scores missing for %d communities: %s", unmatched, missing)
    diagnostics = {"n_matched": int(merged["lopez_gender_climate"].notna().sum()),
                   "n_unmatched": int(unmatched)}
    both = merged[["lopez_gender_climate", "climate_eb"]].dropna()
    if len(both) > 2:
        diagnostics["pearson_r_climate_eb_vs_lopez_gender_climate"] = round(
            float(both["lopez_gender_climate"].corr(both["climate_eb"])), 4)
    return merged, diagnostics


#! <%GTREE 3 main%>
def main(configs):
    """
    Main function to execute the master table build.
    Args:
        configs (dict): Dictionary of loaded and resolved configurations.
    """
    logger.info("running main method...")
    rc = configs["run_time_config"]
    outdir = Path((configs["project_dir"] / configs["directories"]["output_subdir"]))
    outdir.mkdir(parents=True, exist_ok=True)
    inference_paths = configs["paths"].get("inference_results")
    if isinstance(inference_paths, str):
        inference_paths = {"conservative": inference_paths}
    elif not isinstance(inference_paths, dict):
        inference_paths = {k.replace("inference_results", "").strip("_") or "conservative": v
                           for k, v in configs["paths"].items()
                           if k.startswith("inference_results")}
    variants = rc.get("coverage_variants", list(inference_paths.keys()))
    report = {"variants": {}, "configs_used": {"generic": str(configs["generic_config_file"]), "specific_config": str(configs["specific_config_file"])}}
    rel_path = configs["paths"].get("validation_metrics")
    reliability = None
    if rel_path:
        p = Path(rel_path) if Path(rel_path).is_absolute() else Path(configs["project_dir"]) / rel_path
        if p.exists():
            reliability = pd.read_csv(p)
            logger.info("indicator reliability table loaded: %s", p)
    lopez_path = configs["paths"].get("lopez_official_scores")
    lopez = None
    if lopez_path:
        p = Path(lopez_path) if Path(lopez_path).is_absolute() else Path(configs["project_dir"]) / lopez_path
        if p.exists():
            lopez = pd.read_csv(p)
            logger.info("Lopez & Frelat official scores loaded: %s", p)
        else:
            logger.warning("paths.lopez_official_scores configured but not found: %s "
                           "-> analysis table will not carry the adopted x / context controls", p)

    for variant in variants:
        if variant not in inference_paths:
            raise KeyError(f"no inference results path configured for variant '{variant}'")
        path = Path(configs["project_dir"]) / inference_paths[variant] \
            if not Path(inference_paths[variant]).is_absolute() else Path(inference_paths[variant])
        logger.info("variant=%s -> %s", variant, path)
        frag = load_inference_records(path)
        frag = score_fragments(frag, rc)
        vocab, support = vocabulary_tables(frag)
        vocab.to_csv(outdir / f"vocabulary_{variant}.csv", index=False)
        support.to_csv(outdir / f"support_table_{variant}.csv", index=False)
        floor = int(rc["minimum_fragment_floor"])
        med = support.groupby("indicator")["n_both_genders"].median()
        low = med[med < floor]
        low_df = med.rename("median_support").reset_index()
        low_df["below_floor"] = low_df["median_support"] < floor
        low_df.to_csv(outdir / f"low_support_review_{variant}.csv", index=False)
        if reliability is not None:
            f1_col = next((c for c in ("f1", "F1", "validation_f1") if c in reliability.columns), None)
            ind_col = next((c for c in ("indicator", "indicator_id", "predicted_indicator")
                            if c in reliability.columns), None)
            if f1_col and ind_col:
                rel = reliability[[ind_col, f1_col]].copy()
                rel.columns = ["indicator", "validation_f1"]
                rel["low_reliability"] = rel["validation_f1"] < float(rc.get("reliability_f1_threshold", 0.70))
                low_df = low_df.merge(rel.drop_duplicates("indicator"), on="indicator", how="left")
                low_df.to_csv(outdir / f"low_support_review_{variant}.csv", index=False)
                rel.to_csv(outdir / "indicator_reliability.csv", index=False)
            else:
                logger.warning("validation_metrics columns not recognised (need indicator + f1)")
        report["variants"][variant] = {
            "n_records": len(frag), "n_communities": frag["community_code"].nunique(),
            "n_countries": frag["country"].nunique() if "country" in frag.columns else None,
            "indicators": frag["indicator"].nunique(),
            "classifications": frag["classification"].nunique(),
            "low_support_indicators": {str(k): float(v) for k, v in low.items()},
            "scored_unmatched_fragments": int((frag["stance"].isna()
                                               & frag["family"].isin(["norms", "gap", "gender_equality"])).sum())
        }
        if rc.get("survey_only", False):
            logger.info("survey_only=True -> skipping master table for %s", variant)
            continue
        frag.to_csv(outdir / f"fragment_scores_{variant}.csv", index=False)
        cells = aggregate(frag)
        cells = shrink_cells(cells, frag, rc)
        cells.to_csv(outdir / f"cells_{variant}.csv", index=False)
        master = build_master(cells)
        master.to_csv(outdir / f"master_table_{variant}.csv", index=False)
        analysis = build_analysis_table(cells, rc, frag)
        analysis, lopez_diag = join_lopez_scores(analysis, lopez)
        if lopez_diag:
            report["variants"][variant]["lopez_join"] = lopez_diag
        analysis.to_csv(outdir / f"community_analysis_{variant}.csv", index=False)
        if rc.get("evidence_type_arm", True) and "predicted_evidence_type" in frag.columns:
            frag_direct = frag[frag["predicted_evidence_type"].astype(str).str.lower() == "direct_evidence"]
            cells_direct = shrink_cells(aggregate(frag_direct), frag_direct, rc)
            cells_direct.to_csv(outdir / f"cells_direct_{variant}.csv", index=False)
            analysis_direct = build_analysis_table(cells_direct, rc, frag_direct)
            analysis_direct, lopez_diag_d = join_lopez_scores(analysis_direct, lopez)
            if lopez_diag_d:
                report["variants"][variant]["lopez_join_direct_evidence_arm"] = lopez_diag_d
            analysis_direct.to_csv(outdir / f"community_analysis_direct_{variant}.csv", index=False)
            report["variants"][variant]["n_direct_evidence"] = int(len(frag_direct))

    with open(outdir / "data_dictionary.md", "w", encoding="utf-8") as fh:
        fh.write("# Master table data dictionary\n\n"
                 "Row: community (analysis table) / community x gender (master table).\n"
                 "Column naming: `<indicator>|<score>`. Scores: `norm_stance_arm1/arm2` "
                 "(+1 restrictive / -1 egalitarian, nuancing = nuancing_weight), "
                 "`norm_stance_eb` = EB-shrunk arm2 toward country mean "
                 "(`norm_stance_eb_weight` = shrinkage weight), "
                 "`gap_mean/any/wide_arm1/arm2/eb` (ordinal 0/1/2, gap_any = any-gap "
                 "likelihood), `asp_support_arm1/arm2` (category support).\n"
                 "Analysis table: `climate_eb` (internal text-based normative climate, "
                 "robustness measure), `lopez_gender_climate` / `lopez_opportunity` / "
                 "`lopez_connectivity` (adopted x + context controls, Lopez & Frelat "
                 "2022), `country` / `region` (region_mapping), `mediator_<gender>_eb`, "
                 "`gap_mean_eb_<gender>`, `gap_any_arm2_<gender>`, `asp_<code>_<gender>` "
                 "(canonical ASP categories: asp_non/trad/mod/col/buss/unsp), "
                 "`asp_beyond_<gender>` (H1: mod+col+buss+unsp share, asp_non excluded "
                 "from the denominator), `asp_traditional_<gender>`, `asp_non_<gender>`, "
                 "`asp_alignment` (H2, 1 - overlap, lower = more aligned), "
                 "`gap_gender_difference` (H4).\n"
                 "Arm 1 = binary counts; Arm 2 = probability-weighted (indicator_probability).\n"
                 "Coverage variants: conservative = primary (individually reliable "
                 "classifications); inclusive = robustness/exploration; conclusions "
                 "appearing only in inclusive are hypotheses needing verification.\n")
    with open(outdir / "master_table_report.json", "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, default=str)
    logger.info("master_table done -> %s", outdir)


if __name__ == "__main__":
    configs = load_and_validate_configs()
    main(configs)
    if _HAS_SRC:
        log_run_completion(configs["project_dir"], "master_table",
                           Path({"generic": str(configs["generic_config_file"]), "specific_config": str(configs["specific_config_file"])}["specific_config"]).name)

#============================   End Of File   ================================
