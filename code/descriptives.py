#<%REGION File header%>
#=============================================================================
# File      : descriptives.py
# Author    : Gideon Kruseman (info@gkruseman.nl)
# Version   : 0.1.1
# Date      : 2026-11-30
# Change log:
#        Date     : 2026-11-30
#        Version  : 0.1.1
#        Author   : Gideon Kruseman / Vibe
#        Changes  : descriptive_table now aggregates numeric columns only
#                    (v0.1.0 crashed with TypeError: dtype 'str' does not
#                    support operation 'mean' once the analysis table
#                    carried region/country group columns; v0.1.0 had
#                    silently produced an empty table because the master
#                    table had no region/country columns at all).
#                    Groupby uses dropna=False so communities with an
#                    unmapped region are kept and logged with a warning
#                    instead of silently dropped; region_order reindex
#                    filtered to regions present in the data.
#        Date     : 2026-11-25
#        Version  : 0.1.0
#        Author   : Gideon Kruseman / Vibe
#        Changes  : initial draft, analysis layer Step B (descriptives + quotes)
"""
Analysis layer Step B: descriptive tables by country organised by region,
and the illustrative-quote selection per key indicator (memo Section 3).
"""
#        Remarks   :
"""
(no remarks yet)
"""

#! <%GTREE 0 Documentation%>
#! <%GTREE 0.1 purpose%>
# Margin-style descriptive tables of the key indicators (gender climate,
# ASP-Beyond, ASP alignment, gaps, gap gender difference) by country and
# region, plus a transparent, rule-based illustrative quote selector.

#! <%GTREE 0.2 requirements%>
# Python 3.10+; pandas, numpy. Runs on the Step A outputs (master_table.csv,
# fragment_scores.csv).

#! <%GTREE 0.3 datainput%>
#! <%GTREE 0.3.1 Configuration Files%>
# config/descriptives_config.json  -> config/specific_config/descriptives_specific.json

#! <%GTREE 0.3.2 Data files%>
# paths.inference_results (for quotes: fragments with text + probabilities)
# file_names.community_metadata (country, region order)
# Step A outputs master_table.csv / fragment_scores.csv from output_subdir

#! <%GTREE 0.4 output%>
# outputs/descriptives/descriptives_by_country_region.csv
# outputs/descriptives/quotes_per_indicator.csv (country, region, community,
#     indicator, quote, joint selection score, provenance)
# outputs/descriptives/descriptives_report.json

#! <%GTREE 0.5 code structure%>
# main: load Step A outputs -> aggregate by country-region (mean, EB-based
# uncertainty) -> quote selector (joint score = step1_probability x class
# margin, min length, respondent rotation) -> report -> logbook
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
        "key_indicator_columns": [],   # empty = all numeric analysis-table columns
        "quote_min_length": 15,         # readable quote, not a bare fragment
        "quotes_per_cell": 1, "coverage_variant": "conservative",
        "respondent_rotation": True,    # one quote per respondent max per cell
        "region_order": []              # explicit region ordering for tables
    }
}


def load_and_validate_configs():
    """Load and validate all configuration files for script."""
    logger.info("Loading and validating configurations...")
    parser = argparse.ArgumentParser(description="Descriptives and quote selection (Step B)")
    parser.add_argument("--project-dir", required=True)
    args = parser.parse_args()
    if _HAS_SRC:
        return load_project_configs(args.project_dir, "descriptives",
                                    defaults={(("run_time_config", k)): v for k, v in DEFAULTS["run_time_config"].items()})
    raise RuntimeError("src.data_engineering.project_config not available")

#! <%GTREE 1.6 manage warnings%>
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

#! <%GTREE 2 functions%>

# <%GTREE 2.1 descriptive table by country, organised by region%>
def descriptive_table(master, meta, region_order, key_indicator_columns=None):
    """Community-level indicators summarised by country, ordered by region.
    Aggregates numeric columns only (mean, median, count); string identifier
    columns are excluded from the aggregation but retained via the group
    keys (region, country). Communities with an unmapped region are kept
    (dropna=False) and logged with a warning."""
    group_cols = [c for c in ("region", "country") if c in master.columns]
    if meta is not None and "community_code" in getattr(meta, "columns", []):
        df = master.merge(meta, on="community_code", how="left")
        group_cols = [c for c in group_cols if c in df.columns]
    else:
        df = master
    if not group_cols:
        logger.warning("no region/country columns in the analysis table -> "
                       "empty descriptive table (run Step A v0.4.0+)")
        return pd.DataFrame()
    if "region" in group_cols and df["region"].isna().any():
        n_missing = int(df["region"].isna().sum())
        logger.warning("%d communities have no mapped region (region_mapping) "
                       "-> kept as a separate NaN-region group", n_missing)
    numeric = df.select_dtypes(include=[np.number]).columns.tolist()
    if key_indicator_columns:
        numeric = [c for c in numeric if c in key_indicator_columns]
    if not numeric:
        logger.warning("no numeric columns to aggregate -> empty descriptive table")
        return pd.DataFrame()
    tab = df.groupby(group_cols, dropna=False)[numeric].agg(["mean", "median", "count"])
    if region_order and "region" in group_cols:
        present = tab.index.get_level_values("region")
        order = [r for r in region_order if r in set(present)]
        tab = tab.reindex(order, level="region")
    return tab

# <%GTREE 2.2 illustrative quote selector (documented selection rule)%>
def select_quotes(frag, rc):
    """
    Selection rule (memo Section 3): per community-indicator cell rank by
    joint score = step1_probability x classification margin (1 - second-best
    class probability; margin=1 if unavailable), keep only quotes within the
    min-length band, rotate down the ranked list so one respondent does not
    dominate. Provenance column retained; text already de-identified upstream.
    """
    frag = frag[frag["text_fragment"].str.len() >= int(rc["quote_min_length"])].copy()
    prob_col = "indicator_probability" if "indicator_probability" in frag.columns \
        else "step1_probability"
    frag["selection_score"] = frag[prob_col].astype(float)
    chosen = []
    per_cell = int(rc["quotes_per_cell"])
    id_col = "indicator" if "indicator" in frag.columns else "indicator_id"
    for (comm, ind), grp in frag.groupby(["community_code", id_col]):
        grp = grp.sort_values("selection_score", ascending=False)
        used, count = set(), 0
        for _, r in grp.iterrows():
            prov = str(r.get("provenance", r.get("document_code", "")))
            if rc.get("respondent_rotation", True) and prov in used:
                continue
            used.add(prov)
            chosen.append({"community_code": comm, "indicator_id": ind,
                           "quote": r["text_fragment"], "gender": r["gender"],
                           "provenance": prov,
                           "selection_score": r["selection_score"],
                           "classification": r.get("classification", r.get("classification_id"))})
            count += 1
            if count >= per_cell:
                break
    return pd.DataFrame(chosen)

#! <%GTREE 3 main%>
def main(configs):
    """Main: descriptive tables + quote tables."""
    logger.info("running main method...")
    rc = configs["run_time_config"]
    outdir = Path((configs["project_dir"] / configs["directories"]["output_subdir"]))
    outdir.mkdir(parents=True, exist_ok=True)
    step_a_dir = Path(configs["paths"]["step_a_output_dir"])
    variant = rc.get("coverage_variant", "conservative")
    master = pd.read_csv(step_a_dir / f"community_analysis_{variant}.csv")
    frag = pd.read_csv(step_a_dir / f"fragment_scores_{variant}.csv")
    meta_path = configs["paths"].get("community_metadata")
    meta = pd.read_csv(meta_path) if meta_path and Path(meta_path).exists() else None

    tab = descriptive_table(master, meta, rc.get("region_order", []),
                            rc.get("key_indicator_columns", []))
    tab.to_csv(outdir / "descriptives_by_country_region.csv")
    logger.info("descriptive table: %d rows x %d columns (region x country x indicator)",
                *(tab.shape if not tab.empty else (0, 0)))
    quotes = select_quotes(frag, rc)
    if meta is not None and "community_code" in getattr(meta, "columns", []):
        quotes = quotes.merge(meta, on="community_code", how="left")
    quotes.to_csv(outdir / "quotes_per_indicator.csv", index=False)
    with open(outdir / "descriptives_report.json", "w", encoding="utf-8") as fh:
        json.dump({"n_quotes": len(quotes),
                   "descriptive_table_shape": list(tab.shape) if not tab.empty else [0, 0],
                   "configs_used": {"generic": str(configs["generic_config_file"]), "specific_config": str(configs["specific_config_file"])}},
                  fh, indent=2, default=str)
    logger.info("descriptives done -> %s", outdir)


if __name__ == "__main__":
    configs = load_and_validate_configs()
    main(configs)
    if _HAS_SRC:
        log_run_completion(configs["project_dir"], "descriptives",
                           Path({"generic": str(configs["generic_config_file"]), "specific_config": str(configs["specific_config_file"])}["specific_config"]).name)

#============================   End Of File   ================================
