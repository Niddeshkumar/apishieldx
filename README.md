# APIShieldX

APIShieldX is a Flask-based API security gateway that validates incoming requests against an OpenAPI spec and uses anomaly detection to decide whether to allow or block the request.

## Run locally

```powershell
cd c:\Users\kumar\OneDrive\Desktop\project1
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python ml_model\train_model.py
python app_simple.py
```

## Deploy to Render

1. Push this repository to GitHub.
2. Create a new Web Service on Render.
3. Connect the GitHub repository.
4. Use the default build and start commands:
   - Build: `pip install -r requirements.txt`
   - Start: `gunicorn app_simple:app`
5. Render will provide a public URL.

Open the deployed URL and visit `/dashboard.html`.
