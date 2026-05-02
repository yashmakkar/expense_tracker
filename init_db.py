import db


def main() -> None:
    db.init_db()
    print("Database schema initialized successfully.")


if __name__ == "__main__":
    main()
