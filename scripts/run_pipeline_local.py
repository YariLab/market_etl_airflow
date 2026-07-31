"""Run full pipeline without Airflow (for first debugging)."""
from src.extract import run_extract
from src.transform import run_transform
from src.load import run_load
from src.quality import run_quality_checks


if __name__ == "__main__":
    run_extract()
    run_transform()
    run_load()
    run_quality_checks()
    print("LOCAL PIPELINE SUCCESS")