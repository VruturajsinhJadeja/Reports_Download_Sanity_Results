import time
import typing as t
import requests
from colorama import Fore, Style


class ReportTaskClient:
    def __init__(self, base_url: str, auth_token: str, default_headers: t.Optional[dict] = None):
        self.base_url = base_url.rstrip("/")
        self.auth_token = auth_token
        self.default_headers = default_headers or {}

    def _headers(self, lob: str, extra: t.Optional[dict] = None) -> dict:
        headers = {
            "accept": "application/json, text/plain, */*",
            "content-type": "application/json",
            "authorization": self.auth_token,
            "lob": lob,
        }
        headers.update(self.default_headers)
        if extra:
            headers.update(extra)
        return headers

    def start_report_task(self, lob: str, name: str, format: str, logged_in_user: str) -> dict:
        url = f"{self.base_url}/tasks/types/report/execute?source=portal"
        payload = {
            "attributes": {
                "name": name,
                "format": format,
                "loggedInUserName": logged_in_user,
            },
            "lob": lob,
        }
        resp = requests.post(url, json=payload, headers=self._headers(lob))
        resp.raise_for_status()
        return resp.json()

    def get_task_status(self, lob: str, task_id: str) -> dict:
        url = f"{self.base_url}/tasks/{task_id}?source=portal"
        resp = requests.get(url, headers=self._headers(lob))
        resp.raise_for_status()
        return resp.json()


class ReportTaskPoller:
    def __init__(self, client: ReportTaskClient):
        self.client = client

    def wait_for_success(
        self,
        lob: str,
        task_id: str,
        timeout_ms: int = 600_000,
        interval_ms: int = 3_000,
        fail_statuses: t.Iterable[str] = ("FAILED", "FAILURE", "ERROR"),
        verbose: bool = True,
    ) -> bool:
        start_time = time.time()
        deadline = start_time + (timeout_ms / 1000.0)
        attempt = 0
        while True:
            attempt += 1
            data = self.client.get_task_status(lob, task_id)
            features = data.get("features") or []
            status = None
            if features:
                status = (features[0] or {}).get("status")
            # Fallback in case API returns root-level status
            status = status or data.get("status")

            now = time.time()
            elapsed_ms = int((now - start_time) * 1000)
            remaining_ms = max(0, int((deadline - now) * 1000))

            if verbose:
                color = Fore.YELLOW
                if isinstance(status, str):
                    s = status.upper()
                    if s == "SUCCESS":
                        color = Fore.GREEN
                    elif s in {"FAILED", "FAILURE", "ERROR"}:
                        color = Fore.RED
                print(
                    f"{color}[poll]{Style.RESET_ALL} "
                    f"attempt={Fore.CYAN}{attempt}{Style.RESET_ALL} "
                    f"status={Fore.MAGENTA}{status}{Style.RESET_ALL} "
                    f"elapsed={Fore.CYAN}{elapsed_ms}ms{Style.RESET_ALL} "
                    f"remaining={Fore.CYAN}{remaining_ms}ms{Style.RESET_ALL}"
                )

            if isinstance(status, str):
                status_upper = status.upper()
                if status_upper == "SUCCESS":
                    if verbose:
                        print(f"{Fore.GREEN}[poll]{Style.RESET_ALL} completed with {Fore.GREEN}SUCCESS{Style.RESET_ALL}")
                    return True
                if status_upper in {s.upper() for s in fail_statuses}:
                    if verbose:
                        print(f"{Fore.RED}[poll]{Style.RESET_ALL} terminal failure status={Fore.RED}{status_upper}{Style.RESET_ALL}")
                    return False

            if now >= deadline:
                if verbose:
                    print(f"{Fore.RED}[poll]{Style.RESET_ALL} timed out waiting for {Fore.GREEN}SUCCESS{Style.RESET_ALL}")
                return False
            time.sleep(max(0.001, interval_ms / 1000.0))


class ReportDownloadService:
    def __init__(self, base_url: str, auth_token: str, default_headers: t.Optional[dict] = None):
        self.client = ReportTaskClient(base_url, auth_token, default_headers)
        self.poller = ReportTaskPoller(self.client)

    def execute_and_wait(
        self,
        lob: str,
        report_name: str,
        report_format: str,
        user_email: str,
        timeout_ms: int = 600_000,
        interval_ms: int = 3_000,
        verbose: bool = True,
    ) -> bool:
        start = self.client.start_report_task(lob, report_name, report_format, user_email)
        task_id = start.get("id")
        if not task_id:
            # Some APIs return id inside features or a different key
            features = start.get("features") or []
            if features:
                task_id = (features[0] or {}).get("id")
        if not task_id:
            return False
        if verbose:
            initial_status = start.get("status") or (start.get("features") or [{}])[0].get("status")
            print(
                f"{Fore.BLUE}[start]{Style.RESET_ALL} taskId={Fore.CYAN}{task_id}{Style.RESET_ALL} "
                f"initialStatus={Fore.MAGENTA}{initial_status}{Style.RESET_ALL}"
            )
        return self.poller.wait_for_success(lob, task_id, timeout_ms, interval_ms, verbose=verbose)


