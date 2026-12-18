#<%REGION File header%>
#=============================================================================
# File      : __init__.py
# Author    : Gideon Kruseman (info@gkruseman.nl) [lead-developer]
# Version   : 1.0.0
# Date      : 2026-11-02
# Changed   :
# Changed by:
# Remarks   :
"""
#! <%GTREE 0 base documentation%>
#! <%GTREE 0.1 purpose%>
Package init for the QDP data-engineering modules: generic file I/O,
configuration loading, mapping-rule population, dataset operations and the
training/inference data processor classes used by the scripts in scripts/.
"""
#=============================================================================
#<%/REGION File header%>
#! <%GTREE 1 initialization%>
#! <%GTREE 1.1 import libraries%>
from src.data_engineering.config_loader import load_config
from src.data_engineering.file_io import (
    detect_encoding,
    load_csv,
    load_json,
    load_text_lines,
    load_yaml,
    save_json,
    write_csv,
)
from src.data_engineering.mapping_engine import MappingEngine
from src.data_engineering.dataset_ops import (
    analyze_dataset,
    dedupe_entries,
    entry_key,
    filter_by_context_ids,
    find_duplicate_indices,
    find_missing_values,
    load_excluded_context_ids,
    merge_datasets,
    split_by_real_synthetic,
)
from src.data_engineering.training_data_processor_v1_3_0 import DataProcessor, TrainingDataProcessor
from src.data_engineering.inference_data_processor import InferenceDataProcessor
from src.data_engineering import schema

__all__ = [
    "load_config",
    "detect_encoding",
    "load_csv",
    "load_json",
    "load_text_lines",
    "load_yaml",
    "save_json",
    "write_csv",
    "MappingEngine",
    "analyze_dataset",
    "dedupe_entries",
    "entry_key",
    "filter_by_context_ids",
    "find_duplicate_indices",
    "find_missing_values",
    "load_excluded_context_ids",
    "merge_datasets",
    "split_by_real_synthetic",
    "DataProcessor",
    "TrainingDataProcessor",
    "InferenceDataProcessor",
    "schema",
]

#============================   End Of File   ================================