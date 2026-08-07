import os
import yaml
import json
from Pathlib import Path
from logger import GLOBAL_LOGGER as log
from exceptions.custom_exception import ResearchAnalystException


def _project_root() -> Path:
    """
    Determine the absolute path of the project root directory.
    Example:
        /users/neeladnatarajan/automated-research-report-generation/research_and_analysis 
    """
    return Path(__file__).resolve().parents[1]

def load_config(config_path: str | None = None) -> dict:
    """
    Load YAML configuration from a consistent project-level location.
    
        Priority:
        1. Explicit config_path argument (if provided)
        2. CONFIG_PATH environment variable
        3. Default Path: <project_root>/config/configuration.yaml
    
    Args:
        config_path (str | None): Optional explicit config file path.

    Returns:
        dict: Parsed configuration as a dictionary.
    
    Raises:
        ResearchAnalystException: If the configuration file is not found or cannot be loaded.
    """

    try:
        env_path = os.getenv("CONFIG_PATH")

        # Step1: Resolve effective path
        if config_path is None:
            config_path = env_path or str(_project_root() / "config"/ "configuration.yaml")

        path = Path(config_path)
        if not path.is_absolute():
            path = _project_root() / path

        # Step2: Validate existence 
        if not path.exists():
            log.error("Configuration file not found", path=str(path))
            raise FileNotFoundError(f"Configuration file not found at : {path}")

        # Step3: Load YAML
        with open(path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f) or {}

        # Step4: Log config summary (not acutal content)
        top_keys = list(config.keys()) if isinstance(config, dict) else []
        log.info("Configuration loaded successfully", path=str(path), top_keys=top_keys)

        return config

    except Exception as e:
        log.error("[config_loader] Failed to load configuration", error=str(e))
        raise ResearchAnalystException(f"Failed to load configuration file", original_exception=e) from e

# -----------------------------------------------------------------------------------------
#          TEST RUN (Standalone execution for testing purposes)
# -----------------------------------------------------------------------------------------
if __name__ == "__main__":
    try:
        config = load_config()
        print("Configuration loaded successfully:")
        print(json.dumps(config, indent=2))
        log.info("Configuration test run completed successfully")
    except ResearchAnalystException as e:
        log.error("Configuration test run failed", error=str(e))
        print(f"Error: {e}")
    
