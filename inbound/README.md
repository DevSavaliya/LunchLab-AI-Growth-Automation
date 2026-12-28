# Lunch Lab
Independent demonstration for fictional data only. No emails or invitations are sent.

Run with Python 3.12 from this folder.

    python -m pip install -r requirements.txt
    python -m streamlit run streamlit_app.py

For Streamlit Community Cloud, put the extracted project files at the root of a GitHub repository, including .streamlit/config.toml for the theme. Choose streamlit_app.py as the entry point.

The default SQLite database is temporary on Community Cloud. To retain new requests across restarts, set DATABASE_URL in Streamlit Secrets to a PostgreSQL connection string with TLS enabled. Use a dedicated demo database with table creation permission. Never commit credentials. Existing records from other deployments are not imported. The CRM displays only the latest request in this session. Clearing the view leaves the database unchanged. Records older than seven days are removed on the next write.
