#!/usr/bin/env python3
"""
Mac Automation Doctor Free Edition 1.0.3
Read-only, local-first macOS user LaunchAgents background automation diagnostic utility.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import plistlib
import re
import shutil
import stat
import subprocess
import sys
from collections import Counter
from typing import Any

SCHEMA = "MAC_AUTOMATION_DOCTOR_FREE_REPORT_V1"
DEFAULT_PAID_V1_PRODUCT_URL = "https://cenluma.itch.io/mac-automation-doctor"
PAID_V1_PRODUCT_URL = (
    os.environ.get("MAC_AUTOMATION_DOCTOR_PRO_URL", DEFAULT_PAID_V1_PRODUCT_URL).strip()
    or DEFAULT_PAID_V1_PRODUCT_URL
)

# Finding definitions table for Free Edition
FINDING_CATALOG: dict[str, dict[str, str]] = {
    "plist_parse_error": {
        "severity": "HIGH",
        "title": "Invalid Property List Syntax",
        "why_it_matters": "launchd cannot parse this plist file due to XML/binary formatting errors, causing the background service to fail entirely at boot/login.",
        "remediation_guidance": "Run `plutil -lint <plist_path>` in Terminal to see the exact line/syntax error, then edit the plist file to fix malformed tags or structures.",
    },
    "keep_alive_unreported": {
        "severity": "MEDIUM",
        "title": "Review the KeepAlive setting",
        "why_it_matters": "This report cannot represent that KeepAlive value. The rest of the job is still shown.",
        "remediation_guidance": "Check the original file. KeepAlive normally holds a Boolean or a dictionary of conditions.",
    },
    "missing_label": {
        "severity": "MEDIUM",
        "title": "Missing Service Label Key",
        "why_it_matters": "launchd uses the `Label` string key as a unique identifier for job registration and management. Plists without a Label may fail to register or behave unpredictably.",
        "remediation_guidance": "Add a unique reverse-DNS label string (e.g. `<key>Label</key><string>com.user.myservice</string>`) to the plist file.",
    },
    "program_path_missing": {
        "severity": "CRITICAL",
        "title": "Program or executable path missing",
        "why_it_matters": "No program was specified, or an absolute program path could not be found at scan time.",
        "remediation_guidance": "Check the original Program and ProgramArguments settings and confirm where the executable is installed.",
    },
    "program_not_absolute": {
        "severity": "HIGH",
        "title": "Program needs an absolute path",
        "why_it_matters": "An explicit Program must start with /. The scanner did not look up this value.",
        "remediation_guidance": "Check the full executable path with the job owner. A leading tilde is not an absolute path.",
    },
    "program_path_unverified": {
        "severity": "INFO",
        "title": "Program location unverified",
        "why_it_matters": "The location depends on the job's launch context or could not be inspected. This does not establish that the executable is missing.",
        "remediation_guidance": "Check the original program setting. A relative first argument can be valid when Program is absent.",
    },
    "executable_symlink_broken": {
        "severity": "CRITICAL",
        "title": "Broken Executable Symlink",
        "why_it_matters": "The executable path was a symbolic link whose target could not be found at scan time.",
        "remediation_guidance": "Re-create the missing target file, update the symlink to point to a valid binary path with `ln -sf`, or update the plist path directly.",
    },
    "executable_permissions_insecure": {
        "severity": "HIGH",
        "title": "Insecure Executable/Directory Permissions",
        "why_it_matters": "The binary or its parent directory is group- or world-writable, allowing unprivileged local users or scripts to alter or overwrite code executed by background jobs.",
        "remediation_guidance": "Restrict write permissions using `chmod 755 <path>` or `chmod 700 <path>` for binaries and parent directories.",
    },
    "executable_not_executable": {
        "severity": "HIGH",
        "title": "Target Path Is Not Executable",
        "why_it_matters": "The program path is not a regular file or has no execute bits set.",
        "remediation_guidance": "Confirm the intended file and its permissions with the job owner.",
    },
    "working_directory_missing": {
        "severity": "MEDIUM",
        "title": "Working directory missing",
        "why_it_matters": "The absolute WorkingDirectory path was missing at scan time.",
        "remediation_guidance": "Check the working directory specified by the job.",
    },
    "stdout_path_parent_missing": {
        "severity": "MEDIUM",
        "title": "Standard output log directory missing",
        "why_it_matters": "The parent directory of StandardOutPath was missing at scan time.",
        "remediation_guidance": "Check the directory intended for standard output.",
    },
    "stderr_path_parent_missing": {
        "severity": "MEDIUM",
        "title": "Standard error log directory missing",
        "why_it_matters": "The parent directory of StandardErrorPath was missing at scan time.",
        "remediation_guidance": "Check the directory intended for standard error.",
    },
    "duplicate_label": {
        "severity": "HIGH",
        "title": "Duplicate Service Label in User LaunchAgents",
        "why_it_matters": "At least two readable job definitions have the same nonblank Label. This check does not determine which jobs are loaded.",
        "remediation_guidance": "Assign unique reverse-DNS labels (e.g. `com.user.task1`, `com.user.task2`) to each distinct plist file.",
    },
    "invalid_disabled": {
        "severity": "MEDIUM",
        "title": "Disabled is not a Boolean",
        "why_it_matters": "An unexpected value cannot tell you whether this job should load by default.",
        "remediation_guidance": "Review how the job writes its Disabled setting. This check cannot tell if it is running.",
    },
    "invalid_run_at_load": {
        "severity": "MEDIUM",
        "title": "RunAtLoad is not a Boolean",
        "why_it_matters": "This field does not contain a true or false value.",
        "remediation_guidance": "Check the original job definition before changing how it starts.",
    },
    "job_disabled": {
        "severity": "INFO",
        "title": "Disabled Key Present in Plist",
        "why_it_matters": "The plist contains `Disabled=true`. This is only a property-list observation; it does not prove the persistent `launchctl disable` state or current Login Items & Extensions approval.",
        "remediation_guidance": "Confirm the job's actual enabled state before changing anything. Do not infer current launchctl or Background Items state from this plist key alone.",
    },
    "malformed_program_arguments": {
        "severity": "HIGH",
        "title": "Malformed Program / ProgramArguments",
        "why_it_matters": "The program setting is invalid or the argument list is empty or malformed.",
        "remediation_guidance": "Check that Program is a nonblank string if present and ProgramArguments is a nonempty array of strings if present.",
    },
    "disk_space_low": {
        "severity": "HIGH",
        "title": "Home Volume Disk Space Low (< 10 GB)",
        "why_it_matters": "Automations generating temporary files, downloading data, or appending to log files may crash or corrupt data when disk space is exhausted.",
        "remediation_guidance": "Free up disk space on the primary volume by removing old caches, temporary files, or unneeded archives.",
    },
    "memory_pressure_high": {
        "severity": "MEDIUM",
        "title": "Memory Free Percentage Low (< 15%)",
        "why_it_matters": "High memory pressure can cause OS throttling, heavy swap thrashing, or execution failure for memory-intensive background tasks.",
        "remediation_guidance": "Close unnecessary foreground applications or reschedule heavy background jobs to avoid simultaneous memory consumption.",
    },
    "swap_usage_high": {
        "severity": "MEDIUM",
        "title": "High Swap Usage (> 4000 MB)",
        "why_it_matters": "Elevated swap usage indicates RAM overcommitment, which significantly degrades background process execution speed and overall system responsiveness.",
        "remediation_guidance": "Identify memory-heavy processes using Activity Monitor or `top` and restart or optimize them.",
    },
}

for field, title in (
    ("working_directory", "WorkingDirectory"),
    ("stdout_path_parent", "StandardOutPath parent"),
    ("stderr_path_parent", "StandardErrorPath parent"),
):
    FINDING_CATALOG[field + "_unverified"] = {
        "severity": "INFO",
        "title": title + " unverified",
        "why_it_matters": "The setting is not an absolute path or the folder could not be inspected.",
        "remediation_guidance": "Check the original setting and the job's launch context before assuming a folder is missing.",
    }
    FINDING_CATALOG[field + "_not_directory"] = {
        "severity": "MEDIUM",
        "title": title + " is not a directory",
        "why_it_matters": "The path points to a file or another item where a folder was expected.",
        "remediation_guidance": "Confirm which directory the job should use.",
    }

SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}


def run_readonly(cmd: list[str], timeout: int = 5) -> tuple[int, str, str]:
    try:
        p = subprocess.run(cmd, text=True, capture_output=True, timeout=timeout)
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except Exception as e:
        return 127, "", type(e).__name__


def home_redact(value: str, home: pathlib.Path) -> str:
    s = str(value)
    hp = str(home)
    if s == hp:
        return "~"
    if s.startswith(hp + os.sep):
        return "~" + s[len(hp) :]
    return s


def sanitize_value(val: Any, home: pathlib.Path | None = None) -> Any:
    if home is None:
        home = pathlib.Path.home()
    user_name = os.environ.get("USER", home.name)
    if isinstance(val, str):
        res = val
        if str(home) in res:
            res = res.replace(str(home), "~")
        if user_name and user_name != "root" and f"/Users/{user_name}" in res:
            res = res.replace(f"/Users/{user_name}", "~")
        if home.name and f"/Users/{home.name}" in res:
            res = res.replace(f"/Users/{home.name}", "~")

        res = re.sub(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]+", "Bearer [REDACTED]", res)
        res = re.sub(
            r"(?i)(--?(?:api[_-]?key|token|secret|password|passwd|auth))\s+([^\s,;]+)",
            r"\1 [REDACTED]",
            res,
        )
        res = re.sub(
            r"(?i)\b(api[_-]?key|bearer|token|secret|password|passwd|auth)\b\s*[:=]\s*[^\s,;]+",
            r"\1=[REDACTED]",
            res,
        )
        res = re.sub(r"(https?://)([^:]+):([^@]+)@", r"\1[REDACTED]:[REDACTED]@", res)
        res = re.sub(r"([?&](?:token|key|secret)=)[^&]+", r"\1[REDACTED]", res)
        return res
    elif isinstance(val, dict):
        return {k: sanitize_value(v, home) for k, v in val.items()}
    elif isinstance(val, list):
        return [sanitize_value(v, home) for v in val]
    return val


def get_runtime_presence(home: pathlib.Path | None = None) -> dict[str, dict[str, Any]]:
    """Locate tools without running them or reading any personal Shortcuts."""
    home = home if home is not None else pathlib.Path.home()
    runtimes = {
        "python3": "/usr/bin/python3",
        "zsh": "/bin/zsh",
        "bash": "/bin/bash",
        "node": "node",
        "ruby": "/usr/bin/ruby",
        "perl": "/usr/bin/perl",
        "osascript": "/usr/bin/osascript",
        "shortcuts": "/usr/bin/shortcuts",
    }
    res: dict[str, dict[str, Any]] = {}
    for name, executable in runtimes.items():
        found = shutil.which(executable)
        res[name] = {
            "present": found is not None,
            "path": home_redact(found, home) if found else None,
            "version_info": None,
        }
    return res


def system_snapshot(home: pathlib.Path) -> dict[str, Any]:
    rc, macos, _ = run_readonly(["/usr/bin/sw_vers", "-productVersion"], 3)
    rc2, build, _ = run_readonly(["/usr/bin/sw_vers", "-buildVersion"], 3)
    rc3, pressure, _ = run_readonly(["/usr/bin/memory_pressure", "-Q"], 5)
    free_pct = None
    if rc3 == 0:
        m = re.search(r"System-wide memory free percentage:\s*(\d+)%", pressure)
        if m:
            free_pct = int(m.group(1))

    rc4, swap, _ = run_readonly(["/usr/sbin/sysctl", "-n", "vm.swapusage"], 3)
    swap_used_mb = None
    if rc4 == 0:
        m = re.search(r"used\s*=\s*([0-9.]+)([MGT])", swap, re.I)
        if m:
            value = float(m.group(1))
            unit = m.group(2).upper()
            swap_used_mb = round(
                value * (1024 if unit == "G" else 1024 * 1024 if unit == "T" else 1), 1
            )

    du = shutil.disk_usage(home)
    disk_free_gb = round(du.free / (1024**3), 2)
    disk_total_gb = round(du.total / (1024**3), 2)

    try:
        load1, load5, load15 = os.getloadavg()
        load = [round(load1, 2), round(load5, 2), round(load15, 2)]
    except Exception:
        load = None

    env_path = os.environ.get("PATH", "")
    path_dirs = [p for p in env_path.split(os.pathsep) if p]
    common_dirs = ["/usr/bin", "/bin", "/usr/sbin", "/sbin", "/usr/local/bin", "/opt/homebrew/bin"]
    missing_common = [d for d in common_dirs if pathlib.Path(d).is_dir() and d not in path_dirs]

    system_warnings: list[str] = []
    if disk_free_gb < 10.0:
        system_warnings.append("disk_space_low")
    if free_pct is not None and free_pct < 15:
        system_warnings.append("memory_pressure_high")
    if swap_used_mb is not None and swap_used_mb > 4000.0:
        system_warnings.append("swap_usage_high")

    return {
        "macos_version": macos if rc == 0 else "unknown",
        "macos_build": build if rc2 == 0 else "unknown",
        "console_user": "not collected",
        "memory_free_percent": free_pct,
        "swap_used_mb": swap_used_mb,
        "home_disk_free_gb": disk_free_gb,
        "home_disk_total_gb": disk_total_gb,
        "load_average_1_5_15": load,
        "path_dirs": [d for d in path_dirs if d in common_dirs],
        "missing_common_path_dirs": missing_common,
        "runtimes": get_runtime_presence(home),
        "warnings": system_warnings,
    }


def _usable_text(value: Any) -> bool:
    # Validate without changing the original path or label.
    return isinstance(value, str) and bool(value.strip()) and "\x00" not in value


def first_program(obj: dict[str, Any]) -> tuple[str | None, str | None]:
    if "Program" in obj:
        program = obj["Program"] if _usable_text(obj["Program"]) else None
        return program, program
    args = obj.get("ProgramArguments")
    if "BundleProgram" not in obj and isinstance(args, list) and args and _usable_text(args[0]):
        return args[0], None
    return None, None


def _probe(raw: str, *, follow: bool = True) -> tuple[bool | None, os.stat_result | None]:
    """Distinguish a missing absolute path from one we cannot check."""
    if not _usable_text(raw) or not os.path.isabs(raw):
        return None, None
    try:
        return True, os.stat(raw) if follow else os.lstat(raw)
    except FileNotFoundError:
        return False, None
    except (OSError, ValueError, OverflowError):
        return None, None


def check_executable_security(raw: str, st: os.stat_result) -> list[str]:
    warnings: list[str] = []
    if not stat.S_ISREG(st.st_mode) or not st.st_mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH):
        warnings.append("executable_not_executable")
    _, parent = _probe(os.path.dirname(raw))
    if any(item and item.st_mode & (stat.S_IWGRP | stat.S_IWOTH) for item in (st, parent)):
        warnings.append("executable_permissions_insecure")
    return warnings


def path_status(
    raw: str | None, home: pathlib.Path, *, warnings: list[str] | None = None
) -> dict[str, Any]:
    if not _usable_text(raw):
        return {"kind": "missing", "display": None, "exists": None, "is_symlink": None}
    if not os.path.isabs(raw):
        # launchd's lookup context is independent of this Terminal session.
        return {
            "kind": "command_or_relative",
            "display": raw,
            "exists": None,
            "resolved_path": None,
            "is_symlink": None,
            "basename": os.path.basename(raw),
        }
    exists, st = _probe(raw)
    link_exists, link = _probe(raw, follow=False)
    is_link = stat.S_ISLNK(link.st_mode) if link is not None else link_exists
    if warnings is not None:
        if st is not None:
            warnings.extend(check_executable_security(raw, st))
        elif exists is False:
            warnings.append("executable_symlink_broken" if is_link else "program_path_missing")
        else:
            warnings.append("program_path_unverified")
    return {
        "kind": "absolute",
        "display": home_redact(raw, home),
        "exists": exists,
        "is_symlink": is_link,
        "basename": os.path.basename(raw),
    }


def _directory_setting(row: dict[str, Any], field: str, raw: Any, home: pathlib.Path) -> None:
    working = field == "working_directory"
    display = home_redact(raw, home) if isinstance(raw, str) else None
    exists, info = None, None
    if _usable_text(raw) and os.path.isabs(raw):
        exists, info = _probe(raw if working else os.path.dirname(raw))
    is_directory = stat.S_ISDIR(info.st_mode) if info is not None else None
    if working:
        row[field] = {"display": display, "exists": exists, "is_directory": is_directory}
    else:
        row[field] = display
        field += "_parent"
        row[field + "_exists"] = exists
        row[field + "_is_directory"] = is_directory
    if exists is None:
        row["warnings"].append(field + "_unverified")
    elif not exists:
        row["warnings"].append(field + "_missing")
    elif not is_directory:
        row["warnings"].append(field + "_not_directory")


def scan_plist(path: pathlib.Path, home: pathlib.Path) -> dict[str, Any]:
    row: dict[str, Any] = {
        "scope": "user_launch_agent",
        "plist": home_redact(str(path), home),
        "parse_ok": False,
        "label": None,
        "program": {"kind": "unknown", "display": None, "exists": None},
        "warnings": [],
    }

    # A name ending in .plist may be a directory, a link or a special file.
    # Check the target before opening and the actual handle before parsing.
    try:
        try:
            kind = path.stat().st_mode
        except FileNotFoundError:
            if not path.is_symlink():
                raise
            row["warnings"].append("plist_parse_error")
            row["parse_error_type"] = "BrokenPlistSymlink"
            return row
        if not stat.S_ISREG(kind):
            row["warnings"].append("plist_parse_error")
            row["parse_error_type"] = "NotRegularFile"
            return row
        with open(path, "rb", opener=lambda p, flags: os.open(p, flags | os.O_NONBLOCK)) as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                row["warnings"].append("plist_parse_error")
                row["parse_error_type"] = "NotRegularFile"
                return row
            obj = plistlib.load(f)
    except Exception as e:
        row["warnings"].append("plist_parse_error")
        row["parse_error_type"] = type(e).__name__
        return row

    if not isinstance(obj, dict):
        row["warnings"].append("plist_parse_error")
        row["parse_error_type"] = "InvalidPlistRoot"
        row["parse_error_root_type"] = type(obj).__name__
        return row

    row["parse_ok"] = True

    label = obj.get("Label")
    if _usable_text(label):
        row["label"] = label
    else:
        row["warnings"].append("missing_label")

    disabled = obj.get("Disabled")
    if disabled is True:
        row["warnings"].append("job_disabled")
        row["disabled"] = True

    program_raw, explicit_p = first_program(obj)
    warnings = row["warnings"]
    row["program"] = path_status(program_raw, home, warnings=warnings)
    args = obj.get("ProgramArguments")
    invalid_args = "ProgramArguments" in obj and (
        not isinstance(args, list) or not args
        or not all(isinstance(arg, str) and "\x00" not in arg for arg in args)
        or ("Program" not in obj and not _usable_text(args[0]))
    )
    if invalid_args or ("Program" in obj and explicit_p is None):
        warnings.append("malformed_program_arguments")
    if "Program" not in obj and "BundleProgram" in obj:
        # BundleProgram needs app installation context, even if argv is present.
        row["program"]["kind"] = "unknown"
        warnings.append("program_path_unverified")
    elif program_raw is None:
        if "Program" not in obj and "ProgramArguments" not in obj:
            warnings.append("program_path_missing")
    elif row["program"]["kind"] == "command_or_relative":
        warnings.append("program_not_absolute" if explicit_p is not None else "program_path_unverified")

    for key, field in (
        ("WorkingDirectory", "working_directory"),
        ("StandardOutPath", "stdout_path"),
        ("StandardErrorPath", "stderr_path"),
    ):
        if key in obj:
            _directory_setting(row, field, obj[key], home)

    run_at_load = obj.get("RunAtLoad", False)
    if "Disabled" in obj and not isinstance(disabled, bool):
        row["warnings"].append("invalid_disabled")
    if not isinstance(run_at_load, bool):
        row["warnings"].append("invalid_run_at_load")
        run_at_load = None
    keep_alive = obj.get("KeepAlive", False)
    row["run_at_load"] = run_at_load
    # Keep normal Boolean settings and maps, including PathState. Do not
    # serialize unrelated plist data, dates, UIDs or arbitrary nested values.
    if isinstance(keep_alive, bool):
        row["keep_alive"] = keep_alive
    elif isinstance(keep_alive, dict) and all(
        isinstance(key, str) and (
            isinstance(value, bool) or (
                isinstance(value, dict) and all(
                    isinstance(k, str) and isinstance(v, bool) for k, v in value.items()
                )
            )
        ) for key, value in keep_alive.items()
    ):
        row["keep_alive"] = keep_alive
    else:
        row["keep_alive"] = None
        row["warnings"].append("keep_alive_unreported")
    return row


def collect_user_services(home: pathlib.Path, incomplete: list[dict[str, str]] | None = None) -> list[dict[str, Any]]:
    user_agents = home / "Library" / "LaunchAgents"
    rows: list[dict[str, Any]] = []
    try:
        plists = sorted(p for p in user_agents.iterdir() if p.name.endswith(".plist"))
    except FileNotFoundError:
        return rows
    except OSError as error:
        if incomplete is not None:
            incomplete.append({"scope": "user_launch_agent", "reason": type(error).__name__})
        return rows

    for path in plists:
        rows.append(scan_plist(path, home))

    labeled = [r for r in rows if r["parse_ok"] and r["label"] is not None]
    counts = Counter(r["label"] for r in labeled)
    for row in labeled:
        if counts[row["label"]] > 1:
            row["warnings"].append("duplicate_label")
            row["duplicate_label_count"] = counts[row["label"]]

    return rows


def build_finding_details(warning_code: str) -> dict[str, str]:
    catalog_entry = FINDING_CATALOG.get(
        warning_code,
        {
            "severity": "MEDIUM",
            "title": warning_code.replace("_", " ").title(),
            "why_it_matters": "Diagnostic issue detected in user background automation setup.",
            "remediation_guidance": "Review the service configuration plist and associated files.",
        },
    )
    return {
        "code": warning_code,
        "severity": catalog_entry["severity"],
        "title": catalog_entry["title"],
        "why_it_matters": catalog_entry["why_it_matters"],
        "remediation_guidance": catalog_entry["remediation_guidance"],
    }


def summarize(services: list[dict[str, Any]], system_warnings: list[str]) -> dict[str, Any]:
    warning_counts = Counter()
    severity_counts = Counter({"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "INFO": 0})

    for sys_w in system_warnings:
        warning_counts[sys_w] += 1
        sev = FINDING_CATALOG.get(sys_w, {}).get("severity", "MEDIUM")
        severity_counts[sev] += 1

    for row in services:
        for warning in row.get("warnings") or []:
            warning_counts[warning] += 1
            sev = FINDING_CATALOG.get(warning, {}).get("severity", "MEDIUM")
            severity_counts[sev] += 1

    return {
        "service_count": len(services),
        "warning_counts": dict(sorted(warning_counts.items())),
        "severity_counts": dict(severity_counts),
        "services_with_warnings": sum(1 for r in services if r.get("warnings")),
        "parse_failures": sum(1 for r in services if not r.get("parse_ok")),
    }


def markdown_value(value: str) -> str:
    """Keep job-provided text in one code span. JSON retains the original label."""
    return value.replace("\r", "\\r").replace("\n", "\\n").replace("`", "\\x60")


def markdown_report(report: dict[str, Any]) -> str:
    sysinfo = report["system"]
    summary = report["summary"]
    lines = [
        "# Mac Automation Doctor Free Edition Report",
        "",
        f"**Generated at:** {report['generated_at']}",
        f"**Schema:** {report['schema']}",
        "**Edition:** Free (User LaunchAgents Scope)",
        "",
        "## System Overview",
        f"- **macOS:** {sysinfo['macos_version']} (Build {sysinfo['macos_build']})",
        f"- **Memory Free:** {sysinfo['memory_free_percent']}%",
        f"- **Swap Used:** {sysinfo['swap_used_mb']} MB",
        f"- **Home Disk Free:** {sysinfo['home_disk_free_gb']} GB / {sysinfo['home_disk_total_gb']} GB",
        f"- **Load Average (1/5/15m):** {sysinfo['load_average_1_5_15']}",
        "",
        "## Summary Metrics",
        f"- **User Services Scanned:** {summary['service_count']}",
        f"- **Services with Warnings:** {summary['services_with_warnings']}",
        f"- **Plist Parse Failures:** {summary['parse_failures']}",
        "",
        "### Severity Breakdown",
    ]

    for sev in ("CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"):
        count = summary["severity_counts"].get(sev, 0)
        lines.append(f"- **{sev}:** {count}")

    lines += ["", "### Warning Counts"]
    if summary["warning_counts"]:
        for name, count in summary["warning_counts"].items():
            lines.append(f"- `{name}`: {count}")
    else:
        lines.append("- None")

    if sysinfo.get("warnings"):
        lines += ["", "## System Findings"]
        for sys_w in sysinfo["warnings"]:
            det = build_finding_details(sys_w)
            lines += [
                f"### [{det['severity']}] {det['title']} (`{sys_w}`)",
                f"- **Why this matters:** {det['why_it_matters']}",
                f"- **Remediation guidance:** {det['remediation_guidance']}",
                "",
            ]

    lines += ["", "## User Service Findings"]
    findings = [r for r in report["services"] if r.get("warnings")]
    if report.get("incomplete_scopes"):
        lines.append("Incomplete scan. The LaunchAgents folder could not be read. No conclusion about these jobs is possible.")
    elif not findings:
        lines.append("No launchd warnings found in user LaunchAgents.")
    else:
        for row in findings:
            label = row.get("label") or "(label unavailable)"
            scope = row.get("scope", "user_launch_agent")
            plist = row.get("plist", "unknown")
            prog = row.get("program", {}).get("display") or "(program unavailable)"

            label, plist, prog = (markdown_value(s) for s in (label, plist, prog))
            lines += [f"### Service: `{label}` ({scope})", f"- **Plist:** `{plist}`", f"- **Program:** `{prog}`", ""]
            for w in row.get("warnings", []):
                root_type = row.get("parse_error_root_type") if w == "plist_parse_error" else None
                if root_type:
                    det = {
                        "severity": FINDING_CATALOG[w]["severity"],
                        "title": "Invalid Property List Root Type",
                        "why_it_matters": (
                            f"This plist is readable, but its top-level value is {root_type}; "
                            "a launchd job plist must have a dictionary root."
                        ),
                        "remediation_guidance": (
                            "Use a dictionary as the top-level plist value, with launchd "
                            "settings such as Label and ProgramArguments inside it."
                        ),
                    }
                else:
                    det = build_finding_details(w)
                lines += [
                    f"#### [{det['severity']}] {det['title']} (`{w}`)",
                    f"- **Why this matters:** {det['why_it_matters']}",
                    f"- **Remediation guidance:** {det['remediation_guidance']}",
                ]
                if w == "plist_parse_error" and row.get("parse_error_type"):
                    detail = row["parse_error_type"]
                    if root_type:
                        detail += f" (readable root type: {root_type}; expected dictionary)"
                    lines.append(f"- **Parse result:** {detail}")
                lines.append("")

    lines += [
        "## Free edition scope",
        "This report checks only the current user's ~/Library/LaunchAgents folder.",
        "Free also records a local snapshot of macOS version, memory pressure, swap, home-disk space, load average, and PATH/runtime availability.",
        "",
        "## Separate paid Mac Automation Doctor v1",
        "The separate paid v1 ZIP scans the current user's ~/Library/LaunchAgents, /Library/LaunchAgents, and /Library/LaunchDaemons.",
        "With --include-apple, it also scans /System/Library/LaunchAgents and /System/Library/LaunchDaemons.",
        "It checks duplicate labels across the scopes it scans and produces JSON and Markdown reports with local memory, swap, and home-disk information.",
        "The paid v1 does not include interactive HTML reports, historical comparisons/diffs, sanitized support-bundle export, or automatic repairs.",
        "The paid v1 download is a ZIP of Python source and documentation, not a signed macOS app.",
        "",
        f"Paid product page: [Mac Automation Doctor v1]({PAID_V1_PRODUCT_URL})",
        "",
        "## Usage & Safety Notice",
        "Mac Automation Doctor Free Edition does not mutate inspected launchd/system configuration or terminate processes. It only creates the requested local report files.",
        "Review both reports before sharing. Job names, paths and conditions can identify you or your projects.",
        "Review each recommendation manually before altering launchd plists or system configurations.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Mac Automation Doctor Free Edition - Read-only macOS user LaunchAgents diagnostic"
    )
    ap.add_argument("--output", type=pathlib.Path, help="Directory to save generated reports")
    ap.add_argument("--stdout", action="store_true", help="Print Markdown report directly to stdout")
    ap.add_argument("--include-apple", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--diff", type=pathlib.Path, help=argparse.SUPPRESS)
    ap.add_argument("--export-support-bundle", type=pathlib.Path, help=argparse.SUPPRESS)

    args, unknown = ap.parse_known_args()

    # Explain the paid v1 scope without promising features it does not include.
    unavailable_options = []
    if args.include_apple:
        unavailable_options.append("--include-apple")
    if args.diff:
        unavailable_options.append("--diff")
    if args.export_support_bundle:
        unavailable_options.append("--export-support-bundle")

    if unavailable_options:
        print(f"Notice: {', '.join(unavailable_options)} are not run by this Free v1 script.")
        if args.include_apple:
            print("The separate paid v1 scans /Library/LaunchAgents and /Library/LaunchDaemons; --include-apple adds the /System/Library launchd folders.")
            print(f"Paid v1 product page: {PAID_V1_PRODUCT_URL}")
        if args.diff or args.export_support_bundle:
            print("The paid v1 does not include historical comparisons/diffs or sanitized support-bundle export.")

    home = pathlib.Path.home()
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = (args.output or (home / "Desktop" / "Mac-Automation-Doctor-Free-Reports" / stamp)).expanduser()
    out_dir.mkdir(parents=True, exist_ok=True)

    system_info = system_snapshot(home)
    incomplete = []
    services = collect_user_services(home, incomplete)
    summary = summarize(services, system_info.get("warnings", []))

    report: dict[str, Any] = {
        "schema": SCHEMA,
        "edition": "FREE",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "read_only": True,
        "network_used": False,
        "model_used": False,
        "system": system_info,
        "summary": summary,
        "services": services,
        "incomplete_scopes": incomplete,
        "upgrade_info": {
            "pro_features": [
                "Expanded scan of the current user's ~/Library/LaunchAgents, /Library/LaunchAgents, and /Library/LaunchDaemons",
                "Optional Apple system scan of /System/Library/LaunchAgents and /System/Library/LaunchDaemons with --include-apple",
                "Duplicate-label checks across scanned scopes",
                "JSON and Markdown reports with local memory, swap, and home-disk information",
            ],
            "upgrade_url": PAID_V1_PRODUCT_URL,
        },
    }

    json_path = out_dir / "report.json"
    md_path = out_dir / "report.md"

    json_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    md = markdown_report(report)
    md_path.write_text(md, encoding="utf-8")

    if args.stdout:
        print(md)
    else:
        print("MAC_AUTOMATION_DOCTOR_FREE=PARTIAL" if incomplete else "MAC_AUTOMATION_DOCTOR_FREE=PASS")
        print(f"report_json={json_path}")
        print(f"report_md={md_path}")
        print(f"services_scanned={summary['service_count']}")
        print(f"services_with_warnings={summary['services_with_warnings']}")
        print(f"upgrade_url={PAID_V1_PRODUCT_URL}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
