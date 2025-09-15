import argparse
import json
import os
from pathlib import Path
from colorama import Fore, Style, init as colorama_init
from reports_client import ReportDownloadService
from auth_client import fetch_auth_token



def main():
    parser = argparse.ArgumentParser(description="Start and poll report task(s)")
    parser.add_argument("--base-url", required=False, help="Base URL, defaults from config when omitted")
    parser.add_argument("--token", required=False, help="Authorization token (optional, will auto-generate if omitted)")
    parser.add_argument("--lob", required=False, help="LOB header value, defaults from config when omitted")
    parser.add_argument("--report-name", required=False, help="Specific report to run; omit with --all")
    parser.add_argument("--format", default="xlsx")
    parser.add_argument("--user", default="automation@salescode.ai")
    parser.add_argument("--timeout-ms", type=int, default=600000)
    parser.add_argument("--interval-ms", type=int, default=3000)
    parser.add_argument("--config", default=str(Path("config/report_tasks.json").resolve()), help="Path to report config JSON")
    parser.add_argument("--quiet", action="store_true", help="Suppress continuous polling logs")
    parser.add_argument("--all", action="store_true", help="Run all report entries defined in config (excluding 'default')")
    args = parser.parse_args()

    colorama_init(autoreset=True)
    cfg_all = json.loads(Path(args.config).read_text())
    # Determine environment from lob or ENV_TYPE
    env_type = None
    if args.lob:
        if args.lob.lower().endswith('uat'):
            env_type = 'uat'
        else:
            env_type = 'demo'
    if not env_type:
        env_type = os.environ.get('ENV_TYPE', 'demo').lower()
    env_key = f"dabur_{env_type}"
    if env_key not in cfg_all:
        raise SystemExit(f"Config for environment '{env_key}' not found in config file.")
    cfg = cfg_all[env_key]
    default_cfg = (cfg.get("default") or {})
    base_url = args.base_url or default_cfg.get("baseUrl")
    if not base_url:
        raise SystemExit("Missing base URL (pass --base-url or set default.baseUrl in config)")

    lob_default = (default_cfg.get("auth") or {}).get("lob")
    lob_value = args.lob or lob_default
    if not lob_value and not args.all:
        raise SystemExit("Missing lob (pass --lob or set default.auth.lob in config)")

    token = args.token
    if not token:
        # attempt to read credentials from config
        try:
            auth_cfg = (cfg.get("default") or {}).get("auth") or {}
            username = auth_cfg.get("username")
            password = auth_cfg.get("password")
            lob_for_auth = auth_cfg.get("lob") or lob_value
            if not (username and password and lob_for_auth):
                raise ValueError("Missing username/password/lob in config")
            token = fetch_auth_token(base_url, lob_for_auth, username, password, True)
        except Exception as e:
            raise SystemExit(f"Failed to auto-generate token: {e}")

    results_log = []
    def run_one(report_name: str, report_cfg: dict) -> bool:
        lob_for_report = report_cfg.get("lob") or lob_value
        fmt = (report_cfg.get("attributes") or {}).get("format") or args.format
        user_email = args.user
        svc = ReportDownloadService(
            base_url=base_url,
            auth_token=token,
            default_headers={"origin": f"https://{lob_for_report}.salescode.ai"},
        )
        print(
            f"\n{Style.BRIGHT}{Fore.BLUE}=== Running report{Style.RESET_ALL} "
            f"{Fore.CYAN}{report_name}{Style.RESET_ALL} "
            f"{Style.BRIGHT}{Fore.BLUE}for lob{Style.RESET_ALL} "
            f"{Fore.CYAN}{lob_for_report}{Style.RESET_ALL} "
            f"{Style.BRIGHT}{Fore.BLUE}format{Style.RESET_ALL} "
            f"{Fore.CYAN}{fmt}{Style.RESET_ALL} ==="
        )
        try:
            ok = svc.execute_and_wait(
                lob=lob_for_report,
                report_name=report_name,
                report_format=fmt,
                user_email=user_email,
                timeout_ms=args.timeout_ms,
                interval_ms=args.interval_ms,
                verbose=(not args.quiet),
            )
            status = "success" if ok else "failed"
            details = "Downloaded successfully." if ok else "Report failed."
        except Exception as e:
            print(f"{Style.BRIGHT}{Fore.YELLOW}⚠️  SKIPPED{Style.RESET_ALL} {Fore.CYAN}{report_name}{Style.RESET_ALL} - {Fore.RED}{e}{Style.RESET_ALL}\n")
            status = "skipped"
            details = str(e)
            ok = False
        results_log.append({"report": report_name, "status": status, "details": details})
        print(
            f"{Style.BRIGHT}{('✅ ' + Fore.GREEN + 'SUCCESS' if ok else '❌ ' + Fore.RED + 'FAILED')}{Style.RESET_ALL} "
            f"{Fore.CYAN}{report_name}{Style.RESET_ALL}\n"
        )
        return ok

    if args.all:
        overall_ok = True
        for key, val in cfg.items():
            if key == "default":
                continue
            name = (val.get("attributes") or {}).get("name") or key
            if not run_one(name, val or {}):
                overall_ok = False
        # Write results log to results.json
        try:
            with open("results.json", "w") as f:
                json.dump(results_log, f, indent=2)
            print("Results written to results.json")
        except Exception as e:
            print(f"Failed to write results.json: {e}")
        return 0 if overall_ok else 1
    else:
        if not args.report_name:
            raise SystemExit("Missing --report-name (or use --all)")
        val = cfg.get(args.report_name) or {"attributes": {"format": args.format}, "lob": lob_value}
        ok = run_one(args.report_name, val)
        return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())


