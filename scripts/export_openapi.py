
import json
from pathlib import Path

from app.main import app


def main():
    docs_dir = Path(__file__).resolve().parent.parent / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    output_file = docs_dir / "openapi.json"

    output_file.write_text(
        json.dumps(
            app.openapi(),
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"OpenAPI documentation exported: {output_file}")


if __name__ == "__main__":
    main()
