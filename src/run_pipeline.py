
from pathlib import Path
import subprocess
import sys


PROJECT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_DIR / "src"


def run_script(script_name):
    script_path = SRC_DIR / script_name

    print(f"\nRunning: {script_name}", flush=True)

    subprocess.run(
        [sys.executable, str(script_path)],
        check=True,
        cwd=PROJECT_DIR
    )


def main():
    print("=" * 60)
    print("       UNIDATA GUARDIAN - COMPLETE DATA PIPELINE")
    print("=" * 60)

    run_script("data_profiling.py")
    run_script("data_quality.py")
    run_script("remediation_report.py")
    run_script("database_loader.py")
    run_script("verify_database.py")
    run_script("migration_readiness.py")
    run_script("data_quality_dashboard.py")
    run_script("data_risk_analysis.py")

    print("\n" + "=" * 60)
    print("All pipeline components completed successfully.")
    print("=" * 60)


if __name__ == "__main__":
    main()
