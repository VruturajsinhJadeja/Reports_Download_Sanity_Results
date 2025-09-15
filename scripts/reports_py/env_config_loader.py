import json
from pathlib import Path
import os

def get_env_config(lob: str, env: str = None, config_path: str = None):
    """
    Returns the config dictionary for the given lob and environment (demo/uat).
    If env is not provided, it will try to read from the ENV variable ENV_TYPE (default: demo).
    """
    if not config_path:
        config_path = os.path.join(os.path.dirname(__file__), 'config', 'report_tasks.json')
    if not env:
        env = os.environ.get('ENV_TYPE', 'demo').lower()
    if env not in ('demo', 'uat'):
        raise ValueError(f"Unknown environment: {env}. Use 'demo' or 'uat'.")
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    env_key = f"dabur_{env}"
    if env_key not in config:
        raise KeyError(f"Config for environment '{env_key}' not found.")
    
    env_config = config[env_key]
    # Replace lob in all report keys if needed
    result = {}
    for k, v in env_config.items():
        if isinstance(v, dict) and v.get('lob'):
            v = v.copy()
            v['lob'] = lob
        result[k] = v
    return result

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Get config for lob and environment.")
    parser.add_argument('--lob', required=True, help='LOB name (e.g., daburdemo or daburuat)')
    parser.add_argument('--env', choices=['demo', 'uat'], help='Environment (demo or uat)')
    parser.add_argument('--config', help='Path to config file')
    args = parser.parse_args()
    cfg = get_env_config(args.lob, args.env, args.config)
    print(json.dumps(cfg, indent=2))
