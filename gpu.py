"""Run commands on a temporary Colab T4 GPU: upload, run, download, always release the machine.

The job runs by itself on the Colab machine and this PC only checks on it, so a dropped connection does not kill it.
"""
import os, subprocess, sys, time

CHECK_EVERY = 12     # seconds
CHECK_LIMIT = 60     # seconds before a check counts as hung
MAX_MISSED = 8       # checks in a row that may fail before giving up
MAX_MINUTES = 45

JOB = """
import subprocess, sys
code = 0
for cmd in {cmds!r}:
    code = subprocess.run(cmd).returncode
    if code:
        break
open("/content/job.done", "w").write(str(code))
"""
START = """
import os, subprocess, sys
open("/content/job.py", "w").write({job!r})
subprocess.Popen([sys.executable, "/content/job.py"], stdout=open("/content/job.log", "w"), stderr=subprocess.STDOUT,
                 stdin=subprocess.DEVNULL, start_new_session=True, env={{**os.environ, "PYTHONUNBUFFERED": "1"}})
print("JOB started")
"""
CHECK = """
import os
print(open("/content/job.log", errors="replace").read()[-5000:])
print("JOB", open("/content/job.done").read() if os.path.exists("/content/job.done") else "running")
"""


def run_limited(cmd, data, env, seconds):
    """Output of cmd, or b"" when it hangs. The whole process tree is ended, because colab.exe starts a second process."""
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env)
    try:
        return p.communicate(data, timeout=seconds)[0]
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        p.kill()
        return b""


def job_state(output):
    """(state, log) from a check: state is 'started', 'running', an exit code, or None when the check itself failed."""
    log, found, state = output.rpartition("JOB ")
    return (state.split()[0], log.strip()) if found and state.split() else (None, "")


def run_on_gpu(uploads, cmds, downloads):
    """uploads and downloads: [(local path, remote path)]; cmds: argument lists run in order on the GPU machine."""
    name = f"studio-{os.getpid()}"
    env = {**os.environ, "PYTHONUTF8": "1"}

    def colab(*args, tries=1, wait=5):
        for _ in range(tries):
            if subprocess.run(["colab", *map(str, args)], env=env, stdin=subprocess.DEVNULL).returncode == 0:
                return
            time.sleep(wait)
        sys.exit(f"Colab step failed: {args[0]}. " + (
            "No free GPU right now, or the sign-in expired. See FIXES.md." if args[0] == "new" else "See the error above and FIXES.md."))

    def python(code):
        out = run_limited(["colab", "exec", "-s", name, "--timeout", "40"], code.encode(), env, CHECK_LIMIT)
        return job_state(out.decode("utf-8", "replace"))

    try:
        colab("new", "-s", name, "--gpu", "T4", tries=20, wait=30)  # another studio job may be using the one free GPU
        for local, remote in uploads:
            colab("upload", "-s", name, local, remote, tries=3)
        if python(START.format(job=JOB.format(cmds=cmds)))[0] != "started":
            sys.exit("Colab did not start the job. Run the same command again.")
        missed, shown, end = 0, "", time.monotonic() + MAX_MINUTES * 60
        while True:
            time.sleep(CHECK_EVERY)
            state, log = python(CHECK)
            missed = 0 if state else missed + 1
            if missed >= MAX_MISSED or time.monotonic() > end:
                sys.exit("Lost contact with the Colab machine, or it took too long. Check the internet and run the same command again.")
            last = log.splitlines()[-1][:150] if log else ""
            if last and last != shown:
                print(f"  gpu: {last}", flush=True)
                shown = last
            if state == "0":
                break
            if state not in (None, "running"):
                sys.exit(f"{log[-3000:]}\n\nThe GPU job failed. See the error above and FIXES.md.")
        for local, remote in downloads:
            colab("download", "-s", name, remote, local, tries=3)
    finally:
        subprocess.run(["colab", "stop", "-s", name], stdin=subprocess.DEVNULL)


def self_test():
    assert job_state("a\nb\nJOB running\n") == ("running", "a\nb")
    assert job_state("x\nJOB 0\n") == ("0", "x") and job_state("boom\nJOB 1")[0] == "1"
    assert job_state("") == (None, "") and job_state("RuntimeError: Connection was lost.") == (None, "")
    compile(START.format(job=JOB.format(cmds=[["uv", "it's"]])), "start", "exec")
    compile(JOB.format(cmds=[["uv", "it's"]]), "job", "exec")
    hang = [sys.executable, "-c", "import subprocess, sys; subprocess.run([sys.executable, '-c', 'import time; time.sleep(60)'])"]
    start = time.monotonic()
    assert run_limited(hang, b"", None, 2) == b"" and time.monotonic() - start < 15
    assert run_limited([sys.executable, "-c", "print(input())"], b"hi", None, 20).strip() == b"hi"
    print("self-test ok")


if __name__ == "__main__":
    self_test()
