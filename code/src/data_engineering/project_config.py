# project_config.py
# Two-level project configuration loading for all QDP pipeline scripts.
# Convention:
#   - A script takes only --project-dir as command-line argument.
#   - The generic config is read from the standard location:
#     <project_dir>/config/<script_name>_config.json
#     and contains only the link to the specific config file:
#     {"specific_config": "specific_config/<variant>_config.json"}
#   - The specific config is organized in standard sections:
#     directories, file_names, paths, data_file_info, run_time_config,
#     feature_engineering_approaches, class_ml_model_config.
#   - All paths are stored relative to the project directory and are
#     resolved against it, so the project folder is portable.
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

CONFIG_SUBDIR = 'config'
SPECIFIC_CONFIG_SUBDIR = 'specific_config'
DEFAULT_STANDARD_INPUT_DATA_SUBDIR = 'standard_input_data'


def resolve_project_path(project_dir, relative_path):
    """Resolve a configuration path entry against the project directory."""
    return (Path(project_dir) / relative_path).resolve()


def load_generic_config(project_dir, script_name):
    """
    Load the generic configuration file for a script from the standard
    location <project_dir>/config/<script_name>_config.json and return the
    resolved path of the specific configuration file it links to.
    """
    project_dir = Path(project_dir).resolve()
    generic_config_path = project_dir / CONFIG_SUBDIR / f'{script_name}_config.json'
    if not generic_config_path.is_file():
        raise FileNotFoundError(
            f"Generic configuration file not found at standard location: "
            f"{generic_config_path}")
    with open(generic_config_path, encoding='utf-8') as configfile:
        generic_config = json.load(configfile)
    specific = generic_config.get('specific_config')
    if not specific:
        raise ValueError(
            f"Configuration file '{generic_config_path}' is missing the "
            f"required entry: specific_config")
    specific_config_path = (generic_config_path.parent / specific).resolve()
    if not specific_config_path.is_file():
        raise FileNotFoundError(
            f"Specific configuration file not found: {specific_config_path}")
    return project_dir, generic_config_path, specific_config_path


def load_specific_config(specific_config_path, required_sections=None,
                         required_entries=None, defaults=None):
    """
    Load and validate the specific configuration file.
    Args:
        specific_config_path (Path): resolved path of the specific config.
        required_sections (dict): {section: [entries]} that must be present
            and non-empty (empty lists are valid values).
        required_entries (dict): {section: [entries]} that must be present.
        defaults (dict): {(section, key): default_value} applied when the
            entry is missing.
    Returns:
        dict: the specific configuration with defaults applied.
    """
    with open(specific_config_path, encoding='utf-8') as configfile:
        configs = json.load(configfile)
    required_sections = required_sections or {}
    required_entries = required_entries or {}
    missing = [f"{section}.{key}"
               for section, entries in required_sections.items()
               for key in entries
               if configs.get(section, {}).get(key) in (None, "")]
    missing += [f"{section}.{key}"
                for section, entries in required_entries.items()
                for key in entries
                if configs.get(section, {}).get(key) is None]
    if missing:
        raise ValueError(
            f"Specific configuration file '{specific_config_path}' is "
            f"missing required entries: {missing}")
    defaults = defaults or {}
    for (section, key), default in defaults.items():
        configs.setdefault(section, {})
        configs[section].setdefault(key, default)
    return configs


def load_project_configs(project_dir, script_name, required_sections=None,
                         required_entries=None, defaults=None):
    """
    Load and validate the two-level configuration for a script.
    Args:
        project_dir (str/Path): project directory.
        script_name (str): script name without .py extension; determines the
            generic config file name <script_name>_config.json.
        required_sections (dict): required {section: [entries]} (non-empty).
        required_entries (dict): required {section: [entries]} (may be empty
            lists).
        defaults (dict): {(section, key): default_value}.
    Returns:
        dict: the specific configuration with the added keys project_dir,
        generic_config_file, specific_config_file, and resolved paths
        (directories and paths entries resolved against the project dir,
        plus standard_input_data_dir in paths).
    """
    logger.info("Loading and validating configurations for %s...", script_name)
    project_dir, generic_config_path, specific_config_path = load_generic_config(
        project_dir, script_name)
    configs = load_specific_config(specific_config_path, required_sections,
                                   required_entries, defaults)

    # Resolve all path entries against the project directory
    configs['project_dir'] = project_dir
    configs['generic_config_file'] = generic_config_path
    configs['specific_config_file'] = specific_config_path
    configs['paths']['standard_input_data_dir'] = resolve_project_path(
        project_dir,
        configs.get('directories', {}).get(
            'standard_input_data_subdir', DEFAULT_STANDARD_INPUT_DATA_SUBDIR))
    if 'paths' in configs:
        configs['paths'] = {
            key: (resolve_project_path(project_dir, value)
                  if isinstance(value, str) and key != 'standard_input_data_dir'
                  else value)
            for key, value in configs['paths'].items()
        }
    logger.info("Configuration loaded: generic=%s, specific=%s",
                generic_config_path, specific_config_path)
    return configs