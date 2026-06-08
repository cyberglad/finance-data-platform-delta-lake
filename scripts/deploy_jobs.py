"""Deploy Databricks jobs from jobs/*.json"""
import json, argparse
from pathlib import Path
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.jobs import JobSettings


def deploy(env: str):
    client = WorkspaceClient()  # uses DATABRICKS_HOST + DATABRICKS_TOKEN env vars
    jobs_dir = Path("jobs")

    for job_file in jobs_dir.glob("*.json"):
        spec = json.loads(job_file.read_text())
        existing = {j.settings.name: j for j in client.jobs.list()}

        if spec["name"] in existing:
            job_id = existing[spec["name"]].job_id
            client.jobs.reset(job_id=job_id, new_settings=JobSettings.from_dict(spec))
            print(f"  Updated: {spec['name']} (id={job_id})")
        else:
            job = client.jobs.create(**JobSettings.from_dict(spec).__dict__)
            print(f"  Created: {spec['name']} (id={job.job_id})")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--env", default="dev")
    args = p.parse_args()
    deploy(args.env)
