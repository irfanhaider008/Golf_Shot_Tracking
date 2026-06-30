"""Application entry point."""

from app import create_app
from app.config_loader import load_project_config

config = load_project_config()
app = create_app(config)

if __name__ == "__main__":
    app.run(
        host=config["app"]["host"],
        port=config["app"]["port"],
        debug=config["app"]["debug"],
    )
