"""Run prompts through the Mistral Vibe CLI in an isolated home, in parallel.

Each worker gets its own VIBE_HOME, so a run sees no personal rules, hooks or
skills, and parallel starts do not fight over the same cache files.
"""

from __future__ import annotations

import json
import os
import queue
import shutil
import subprocess
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Job:
    key: str
    prompt: str
    model: str
    skill_dirs: list[Path] = field(default_factory=list)
    system_prompt: str | None = None
    time_limit: int = 600
    meta: dict = field(default_factory=dict)


def decode(data: bytes) -> str:
    """Vibe writes to a pipe in the Windows code page on some systems, in UTF-8 on others."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("cp1252", "replace")


def _load_env_key(name: str) -> None:
    """Take the key from Vibe's own .env if the shell does not provide it."""
    if os.environ.get(name):
        return
    env_file = Path.home() / ".vibe" / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        if line.startswith(f"{name}="):
            os.environ[name] = line.split("=", 1)[1].strip().strip("'\"")


def _tool_calls(session_dir: Path) -> list[dict]:
    calls = []
    for path in sorted(session_dir.rglob("*.jsonl")) + sorted(session_dir.rglob("*.json")):
        text = path.read_text(encoding="utf-8", errors="replace")
        for line in text.splitlines() if path.suffix == ".jsonl" else [text]:
            try:
                stack = [json.loads(line)]
            except ValueError:
                continue
            while stack:
                node = stack.pop()
                if isinstance(node, dict):
                    name = node.get("toolName") or node.get("tool_name")
                    if name:
                        arguments = node.get("input") or node.get("args") or node.get("arguments")
                        calls.append({"tool": name, "input": arguments})
                    stack.extend(node.values())
                elif isinstance(node, list):
                    stack.extend(node)
    seen, unique = set(), []
    for call in calls:
        ident = json.dumps(call, sort_keys=True, ensure_ascii=False)
        if ident not in seen:
            seen.add(ident)
            unique.append(call)
    return unique


def run_job(job: Job, home: Path) -> dict:
    skills = home / "skills"
    shutil.rmtree(skills, ignore_errors=True)
    skills.mkdir()
    for source in job.skill_dirs:
        shutil.copytree(source, skills / source.name)

    with tempfile.TemporaryDirectory(prefix="tte-", ignore_cleanup_errors=True) as tmp:
        work = Path(tmp) / "work"
        out = Path(tmp) / "out"
        work.mkdir()
        prompt_file = Path(tmp) / "prompt.txt"
        prompt_file.write_text(job.prompt, encoding="utf-8")
        command = [
            shutil.which("vibe") or "vibe", "--prompt-file", str(prompt_file), "--model", job.model,
            "--workdir", str(work), "--trust", "--auto-approve", "--output", "text",
            "--output-dir", str(out), "--time-limit", str(job.time_limit), "--max-turns", "40",
        ]
        if job.system_prompt:
            system_file = Path(tmp) / "system.txt"
            system_file.write_text(job.system_prompt, encoding="utf-8")
            command += ["--system-prompt-file", str(system_file), "--enabled-tools", "none"]
        env = dict(os.environ, VIBE_HOME=str(home), PYTHONUTF8="1")
        started = time.time()
        try:
            proc = subprocess.run(command, env=env, capture_output=True, timeout=job.time_limit + 90,
                                  stdin=subprocess.DEVNULL)
            text = decode(proc.stdout).strip()
            error = "" if proc.returncode == 0 else proc.stderr.decode("utf-8", "replace")[-600:]
        except subprocess.TimeoutExpired:
            text, error = "", "timeout"
        export = {}
        if (out / "export.json").exists():
            export = json.loads((out / "export.json").read_text(encoding="utf-8"))
        files = {}
        for path in work.rglob("*"):
            if path.is_file() and path.stat().st_size < 60_000 and path.suffix in {".md", ".txt"}:
                files[str(path.relative_to(work))] = path.read_text(encoding="utf-8", errors="replace")
        return {
            "key": job.key, "model": job.model, **job.meta, "text": text, "files": files,
            "error": error, "seconds": round(time.time() - started, 1),
            "usage": export.get("usage"), "cost_usd": export.get("cost_usd"),
            "steps": export.get("steps"), "tools": _tool_calls(out) if out.exists() else [],
        }


def run_all(jobs: list[Job], results: Path, config: Path, workers: int = 8) -> list[dict]:
    """Run every job that has no successful record yet. Appends to a JSONL file."""
    _load_env_key("MISTRAL_API_KEY")
    results.parent.mkdir(parents=True, exist_ok=True)
    done = {}
    if results.exists():
        for line in results.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if record["text"] and not record["error"]:
                done[record["key"]] = record
    todo = [job for job in jobs if job.key not in done]
    print(f"{len(done)} done, {len(todo)} to run", flush=True)

    root = Path(tempfile.mkdtemp(prefix="tte-homes-"))
    homes: queue.Queue[Path] = queue.Queue()
    for index in range(workers):
        home = root / f"h{index}"
        home.mkdir()
        shutil.copy(config, home / "config.toml")
        homes.put(home)
    lock = threading.Lock()

    def work(job: Job) -> None:
        for attempt in range(3):
            home = homes.get()
            try:
                record = run_job(job, home)
            finally:
                homes.put(home)
            if record["text"] and not record["error"]:
                break
            time.sleep(5 * (attempt + 1))
        with lock:
            with results.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            if record["text"] and not record["error"]:
                done[job.key] = record
            print(f"{'ok ' if not record['error'] else 'ERR'} {job.key} {record['seconds']}s "
                  f"${record['cost_usd'] or 0:.4f} {record['error'][-160:]}", flush=True)

    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(work, todo))
    shutil.rmtree(root, ignore_errors=True)
    return [done[job.key] for job in jobs if job.key in done]
