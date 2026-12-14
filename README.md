# RDXINFO FF Info API (Vercel Python)

## Files Included
- `api/ff-info.py`: Serverless Python endpoint handling `/api/ff-info?uid=<UID>` with CORS headers, 60s cache, and clear status handling.
- `vercel.json`: Rewrite rule mapping `/api/ff-info` to `api/ff-info.py`.
- `requirements.txt`: Python dependencies (`requests`).

## Deploy to Vercel via GitHub
1. Extract this ZIP and push the files to a GitHub repository.
2. Import the repository into Vercel and deploy.
3. Call `https://<your-project>.vercel.app/api/ff-info?uid=6528148690`.
