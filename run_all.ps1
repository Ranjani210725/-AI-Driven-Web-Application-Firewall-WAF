Start-Process -FilePath "python" -ArgumentList "Backend/backend.py"
Start-Process -FilePath "python" -ArgumentList "Dashboard/app.py"
python waf_scripts/train_model.py
Start-Process -FilePath "python" -ArgumentList "waf_scripts/proxy.py"
