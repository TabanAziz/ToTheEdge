"""Run prompts through Claude Code in headless mode without personal settings."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


# The skill has to read its own files and start its draw script. Nothing else is allowed.
ALLOWED = ",".join(["Skill", "Read", "Glob"] + [f"{shell}({start}:*)" for shell in ("Bash", "PowerShell")
                                                for start in ("python3", "python", "py", "cd")])


def run_job(job) -> dict:
    with tempfile.TemporaryDirectory(prefix="tte-", ignore_cleanup_errors=True) as tmp:
        work = Path(tmp) / "work"
        work.mkdir()
        command = [
            shutil.which("claude") or "claude", "-p", "--model", job.model, "--setting-sources", "",
            "--strict-mcp-config", "--no-session-persistence", "--output-format", "stream-json", "--verbose",
            "--permission-mode", "default", "--allowedTools", ALLOWED,
            "--disallowedTools", "WebSearch,WebFetch,Agent,Write,Edit",
        ]
        if job.system_prompt:
            command += ["--system-prompt", job.system_prompt, "--tools", ""]
        for source in job.skill_dirs:
            plugin = Path(tmp) / "plugins" / source.name
            shutil.copytree(source, plugin / "skills" / source.name)
            (plugin / ".claude-plugin").mkdir()
            (plugin / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": source.name}))
            command += ["--plugin-dir", str(plugin)]
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC"))}
        started = time.time()
        text, error, cost, usage, tools = "", "", None, None, []
        try:
            proc = subprocess.run(command, input=job.prompt.encode(), env=env, cwd=work,
                                  capture_output=True, timeout=job.time_limit)
            for line in proc.stdout.decode("utf-8", "replace").splitlines():
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if event.get("type") == "assistant":
                    for block in event["message"]["content"]:
                        if block.get("type") == "tool_use":
                            tools.append({"tool": block["name"], "input": block["input"]})
                if event.get("type") == "result":
                    text, cost, usage = event.get("result") or "", event.get("total_cost_usd"), event.get("usage")
                    if event.get("is_error"):
                        error = text or "error"
            if not text and not error:
                error = proc.stderr.decode("utf-8", "replace")[-500:] or "no output"
        except subprocess.TimeoutExpired:
            error = "timeout"
        return {"key": job.key, "model": job.model, **job.meta, "text": text, "error": error,
                "seconds": round(time.time() - started, 1), "usage": usage, "cost_usd": cost, "tools": tools}


def run_all(jobs, results: Path, workers: int = 6) -> list[dict]:
    results.parent.mkdir(parents=True, exist_ok=True)
    done = {}
    if results.exists():
        for line in results.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if record["text"] and not record["error"]:
                done[record["key"]] = record
    todo = [job for job in jobs if job.key not in done]
    print(f"{len(done)} done, {len(todo)} to run", flush=True)
    lock = threading.Lock()

    def work(job):
        record = run_job(job)
        with lock:
            with results.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            if not record["error"]:
                done[job.key] = record
            else:
                print("ERR", job.key, record["error"][-200:], flush=True)

    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(work, todo))
    return [done[job.key] for job in jobs if job.key in done]
