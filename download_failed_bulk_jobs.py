import os
import requests
from datetime import datetime

# ============================================================
#  CONFIGURATION  —  just fill these in
# ============================================================
INSTANCE_URL  = "<INSTANCE_URL>"   # Salesforce instance URL
ACCESS_TOKEN  = "<ACCESS_TOKEN>"                    # Bearer access token (expires; don't commit to git)
API_VERSION   = "v59.0"
CUSTOMER_NAME = "CDK"                                            # used only for naming the output folder

# Where the files get saved
BASE_FOLDER = r"<BASE_FOLDER>"

# Optional: paste your 18-digit Bulk API 2.0 Job IDs here.
# Leave the list empty to be prompted to paste them at runtime instead.
JOB_IDS = [
    # "750XXXXXXXXXXXXXXX",
]
# ============================================================


def get_job_ids():
    """Return JOB_IDS from config, or prompt for them if the list is empty."""
    raw = list(JOB_IDS)
    if not raw:
        print("\nPaste your list of 18-digit Job IDs (comma, space, or newline separated).")
        print("Press Enter on an empty line when you're done:\n")
        lines = []
        while True:
            line = input()
            if line.strip() == "":
                break
            lines.append(line)
        raw = " ".join(lines).replace(",", " ").split()

    valid = [j.strip() for j in raw if len(j.strip()) == 18 and j.strip().startswith("7")]
    return valid


def download_failed_results(job_id, folder):
    """Download the raw failed-results CSV for a single Bulk API 2.0 ingest job (saved as-is)."""
    url = f"{INSTANCE_URL}/services/data/{API_VERSION}/jobs/ingest/{job_id}/failedResults/"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Accept": "text/csv",
    }

    try:
        response = requests.get(url, headers=headers, timeout=120)
    except requests.RequestException as e:
        print(f"❌ {job_id}: request error - {e}")
        return None

    if response.status_code == 200:
        file_path = os.path.join(folder, f"{job_id}_failedResults.csv")
        with open(file_path, "w", encoding="utf-8", newline="") as f:
            f.write(response.text)
        print(f"✅ Downloaded {job_id}_failedResults.csv")
        return file_path

    print(f"❌ {job_id}: {response.status_code} - {response.text[:200]}")
    return None


def main():
    job_ids = get_job_ids()
    if not job_ids:
        print("❌ No valid Job IDs found.")
        return

    date_str = datetime.today().strftime("%m%d%Y")
    folder = os.path.join(BASE_FOLDER, date_str, CUSTOMER_NAME)
    os.makedirs(folder, exist_ok=True)
    print(f"\n📁 Download folder: {folder}")

    print(f"\n📥 Downloading failed results for {len(job_ids)} job(s)...")
    ok = 0
    for job_id in job_ids:
        if download_failed_results(job_id, folder):
            ok += 1

    print(f"\n📦 Done. {ok} of {len(job_ids)} file(s) downloaded to:\n   {folder}")


if __name__ == "__main__":
    main()