# Backend Deployment

Use these values when creating a Python web service:

```text
Root Directory: backend
Build Command: pip install -r requirements.txt
Start Command: python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

After deployment, copy the backend URL. It will look like:

```text
https://your-service-name.onrender.com
```

Use that URL as the frontend `VITE_API_URL`.
