# Deployment Guide (Render.com)

Since the target PC doesn't have Python, the best way to run this is to **Deploy it to the Cloud**.

We will use **Render** (free tier supports Docker).

## Steps to Deploy

1.  **Push Code to GitHub**:
    - Create a new repository on GitHub.
    - Upload all files from this folder to the repository.

2.  **Deploy on Render**:
    - Go to [dashboard.render.com](https://dashboard.render.com/).
    - Click **"New +"** -> **"Web Service"**.
    - Connect your GitHub repository.
    - **Settings**:
        - **Runtime**: Docker
        - **Region**: Singapore (or nearest)
        - **Branch**: main
        - **Plan**: Free
    - Click **"Create Web Service"**.

## How it Works
- The `Dockerfile` installs Python and all dependencies automatically.
- The `entrypoint.sh` script starts BOTH the Backend (API) and Frontend (Dashboard).
- Render will give you a public URL (e.g., `https://smart-api-123.onrender.com`).
- **Open that URL** on your friend's PC to use the dashboard!

## Important Note
- On the Free Tier, the database (`sql_app_v2.db`) will **reset** every time the app restarts or you deploy new code. This is fine for a hackathon demo!
