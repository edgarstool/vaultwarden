"""Allow running the CLI as `python -m edgar_vault_theme`."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
