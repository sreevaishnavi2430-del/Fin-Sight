"""Build the Vite frontend before Vercel deploys the FastAPI app."""
from pathlib import Path
import os
import shutil
import subprocess


ROOT = Path(__file__).resolve().parent
FRONTEND = ROOT / "frontend"
NPM = shutil.which("npm.cmd" if os.name == "nt" else "npm")

if NPM is None:
    raise SystemExit("npm was not found; install Node.js before building the frontend.")


def run_npm(*args: str) -> None:
    # shutil.which returns the .cmd shim on Windows; invoke it through cmd.exe.
    if os.name == "nt":
        command = f'call "{NPM}" ' + " ".join(args)
        subprocess.run(command, check=True, shell=True, cwd=FRONTEND)
    else:
        subprocess.run([NPM, *args], check=True, cwd=FRONTEND)


run_npm("ci")
run_npm("run", "build")
