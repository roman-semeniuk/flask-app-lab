import os
from app import create_app

config_name = os.environ.get("FLASK_ENV", "default")
if config_name not in ("development", "testing", "production", "default"):
    config_name = "default"

app = create_app(config_name)

if __name__ == "__main__":
    app.run()
