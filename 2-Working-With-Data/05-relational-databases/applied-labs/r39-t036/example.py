
import sqlite3


def create_items_table(connection):
    connection.execute("""
        CREATE TABLE items (
            name TEXT,
            category TEXT
        )
    """)

    connection.executemany(
        "INSERT INTO items (name, category) VALUES (?, ?)",
        [
            ("tea", "drink"),
            ("rice", "food"),
            ("coffee", "drink"),
        ],
    )


def get_items_by_category(connection, category):
    cursor = connection.execute(
        "SELECT name FROM items WHERE category = ? ORDER BY name",
        (category,),
    )
    return [row[0] for row in cursor.fetchall()]


def main():
    connection = sqlite3.connect(":memory:")

    try:
        create_items_table(connection)

        print(get_items_by_category(connection, "drink"))
        print(get_items_by_category(connection, "food"))
        print(get_items_by_category(connection, "drink' OR '1'='1"))
    finally:
        connection.close()


if __name__ == "__main__":
    main()


import sqlite3


def create_items_table(connection):
    connection.execute("""
        CREATE TABLE items (
            name TEXT,
            category TEXT
        )
    """)

    connection.executemany(
        "INSERT INTO items (name, category) VALUES (?, ?)",
        [
            ("tea", "drink"),
            ("rice", "food"),
            ("coffee", "drink"),
        ],
    )


def get_items_by_category(connection, category):
    cursor = connection.execute(
        "SELECT name FROM items WHERE category = ? ORDER BY name",
        (category,),
    )
    return [row[0] for row in cursor.fetchall()]


def main():
    connection = sqlite3.connect(":memory:")

    try:
        create_items_table(connection)

        print(get_items_by_category(connection, "drink"))
        print(get_items_by_category(connection, "food"))
        print(get_items_by_category(connection, "drink' OR '1'='1"))
    finally:
        connection.close()


if __name__ == "__main__":
    main()
