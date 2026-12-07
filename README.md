# VerifyX Parallel Processor

Automated number verification using GitHub Actions with parallel processing.

## How to Use

1. **Upload your Excel/CSV file** to this repository (must have a column named `Number`).
2. Go to the **Actions** tab.
3. Click on **"VerifyX Parallel Processor"** on the left.
4. Click **"Run workflow"** (top right).
5. Fill in the details:
   - `excel_file`: Your file name (e.g., `numbers.xlsx`)
   - `website_url`: Target website URL
   - `parallel_jobs`: Number of parallel jobs (1-20, recommend 10)
6. Click **"Run workflow"**.
7. Wait for completion (live logs available).
8. Download the final result from the **Artifacts** section at the bottom of the workflow run.

## Notes
- Free tier: 2000 minutes/month.
- Ubuntu runners are used (1x minute cost).
- Max 6 hours per job.
