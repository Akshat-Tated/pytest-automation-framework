import os
import re
import yaml
from dotenv import load_dotenv


class ConfigReader:

    @staticmethod
    def read_config():
        """Load env.yaml and substitute ${VAR_NAME} placeholders with values
        from the .env file (or the real environment, whichever is set first).

        Keeps all test-data logic in YAML while keeping secrets out of source
        control — the .env file is gitignored.
        """
        load_dotenv()  # populates os.environ from .env (silently skipped if absent)

        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "config",
            "env.yaml",
        )

        with open(config_path, "r") as file:
            raw = file.read()

        def _substitute(match):
            var_name = match.group(1)
            value = os.environ.get(var_name)
            if value is None:
                raise EnvironmentError(
                    f"Required env var '{var_name}' is not set. "
                    f"Did you create a .env file from .env.example?"
                )
            return value

        substituted = re.sub(r"\$\{([^}]+)\}", _substitute, raw)
        return yaml.safe_load(substituted)