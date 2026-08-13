from config.db_config import execute, fetch_all, fetch_one

class CategoryModel:
    def create(self, category_name: str, description: str) -> int:
        last_id, _ = execute(
            "INSERT INTO categories (category_name, description) VALUES (%s, %s)",
            (category_name, description),
        )
        return last_id

    def get_by_id(self, category_id: int):
        return fetch_one("SELECT * FROM categories WHERE id = %s", (category_id,))

    def get_by_name(self, category_name: str):
        return fetch_one("SELECT * FROM categories WHERE category_name = %s", (category_name,))

    def list_all(self):
        return fetch_all("SELECT * FROM categories ORDER BY id")

    def update(self, category_id: int, category_name: str, description: str) -> None:
        execute(
            "UPDATE categories SET category_name = %s, description = %s WHERE id = %s",
            (category_name, description, category_id),
        )

    def delete(self, category_id: int) -> bool:
        _, rowcount = execute("DELETE FROM categories WHERE id = %s", (category_id,))
        return rowcount > 0

    def count_assets_in_category(self, category_id: int) -> int:
        row = fetch_one(
            "SELECT COUNT(*) AS cnt FROM assets WHERE category_id = %s", (category_id,)
        )
        return row["cnt"]
