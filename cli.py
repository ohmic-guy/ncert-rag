"""CLI entrypoint for NCERT RAG."""

from config.settings import get_settings


def main() -> None:
    settings = get_settings()
    print(f"NCERT RAG ready for database: {settings.mongo_db_name}")


if __name__ == "__main__":
    main()
