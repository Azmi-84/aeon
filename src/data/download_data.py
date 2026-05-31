import logging
import shutil
import sys
import zipfile
from pathlib import Path

from kaggle.api.kaggle_api_extended import KaggleApi

from src.config.config_loader import PROJECT_ROOT, load_config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


def download_data(dataset_slug: str, output_dir: str | Path) -> Path:
    """
    Downloads, unzips, and saves a dataset from Kaggle to the specified output directory.
    """

    output_dir = Path(output_dir).resolve()
    staging_dir = output_dir.parent / f"_staging_{output_dir.name}"

    try:
        # Authenticate with Kaggle API
        try:
            logger.info("Authenticating with Kaggle API...")
            api = KaggleApi()
            api.authenticate()
        except Exception as e:
            logger.error(f"Failed to authenticate with Kaggle API: {e}")
            sys.exit(1)

        # Create staging directories
        try:
            staging_dir.mkdir(parents=True, exist_ok=True)
            output_dir.parent.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            logger.error(f"Failed to create staging directory: {e}")
            sys.exit(1)

        # Download raw dataset
        try:
            logger.info(f"Downloading raw dataset '{dataset_slug}'...")
            api.dataset_download_files(dataset_slug, path=staging_dir, unzip=False)
        except Exception as e:
            logger.error(f"Failed to download raw dataset: {e}")
            sys.exit(1)

        # Resolve download path
        dataset_name = dataset_slug.split("/")[-1]
        zip_file_path = staging_dir / f"{dataset_name}.zip"

        if not zip_file_path.exists():
            logger.error(f"Downloaded file not found: {zip_file_path}")
            sys.exit(1)

        # Unzip the downloaded file
        try:
            logger.info("Unzipping downloaded file...")
            with zipfile.ZipFile(zip_file_path, "r") as zip_ref:
                zip_ref.extractall(staging_dir)
        except Exception as e:
            logger.error(f"Failed to unzip downloaded file: {e}")
            sys.exit(1)

        # Place to Final Destination
        try:
            if zip_file_path.exists():
                zip_file_path.unlink()

            if output_dir.exists():
                logger.warning(
                    f"Destination {output_dir} already exists. Overwriting..."
                )
                shutil.rmtree(output_dir)

            logger.info(f"Moving finalized assets to production path: {output_dir}")
            shutil.move(str(staging_dir), str(output_dir))
            logger.info("Dataset safely placed.")
        except Exception as e:
            logger.error(f"Failed to place dataset in final directory: {e}")
            sys.exit(1)

    finally:
        if staging_dir.exists():
            shutil.rmtree(staging_dir)

    return output_dir


if __name__ == "__main__":
    # 2. Extract configuration properties dynamically
    cfg = load_config()

    DATASET_SLUG = cfg["dataset"]["slug"]

    # We append the relative path from yaml to the absolute PROJECT_ROOT
    TARGET_DIR = PROJECT_ROOT / cfg["dataset"]["output_dir"]

    # 3. Execute with configuration file settings
    final_path = download_data(dataset_slug=DATASET_SLUG, output_dir=TARGET_DIR)
    logger.info(f"Pipeline completed dynamically. Asset ready at: {final_path}")
