from config.db_config import execute, fetch_all, fetch_one

_ASSET_SELECT = """
    SELECT a.*, c.category_name AS category_name
    FROM assets a
    LEFT JOIN categories c ON a.category_id = c.id
"""

class AssetModel:
    _SORT_OPTIONS = {
        "NAME": "a.asset_name ASC",
        "VALUE_LOW": "a.asset_value ASC",
        "VALUE_HIGH": "a.asset_value DESC",
    }

    def create(self, asset_name, asset_model, serial_number, asset_status,
               manufacturing_date, expiry_date, asset_value, category_id) -> int:
        last_id, _ = execute(
            """INSERT INTO assets
               (asset_name, asset_model, serial_number, asset_status,
                manufacturing_date, expiry_date, asset_value, category_id)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (asset_name, asset_model, serial_number, asset_status,
             manufacturing_date, expiry_date, asset_value, category_id),
        )
        return last_id

    def get_by_id(self, asset_id: int):
        return fetch_one(_ASSET_SELECT + " WHERE a.id = %s", (asset_id,))

    def list_all(self):
        return fetch_all(_ASSET_SELECT + " ORDER BY a.id")

    def list_by_status(self, status: str):
        return fetch_all(_ASSET_SELECT + " WHERE a.asset_status = %s ORDER BY a.id", (status,))

    def search(self, status: str, keyword: str = None, category_name: str = None, sort_by: str = None):
        where_clauses = ["a.asset_status = %s"]
        params = [status]

        if keyword:
            where_clauses.append("(a.asset_name LIKE %s OR a.asset_model LIKE %s)")
            like_pattern = f"%{keyword}%"
            params.extend([like_pattern, like_pattern])

        if category_name:
            where_clauses.append("c.category_name LIKE %s")
            params.append(f"%{category_name}%")

        order_clause = self._SORT_OPTIONS.get(sort_by, self._SORT_OPTIONS["NAME"])
        sql = (
            _ASSET_SELECT + " WHERE " + " AND ".join(where_clauses)
            + f" ORDER BY {order_clause}"
        )
        return fetch_all(sql, tuple(params))

    def update(self, asset_id, asset_name, asset_model, serial_number,
               manufacturing_date, expiry_date, asset_value, category_id) -> None:
        execute(
            """UPDATE assets
               SET asset_name = %s, asset_model = %s, serial_number = %s,
                   manufacturing_date = %s, expiry_date = %s, asset_value = %s,
                   category_id = %s
               WHERE id = %s""",
            (asset_name, asset_model, serial_number, manufacturing_date,
             expiry_date, asset_value, category_id, asset_id),
        )

    def update_status(self, asset_id: int, status: str) -> None:
        execute("UPDATE assets SET asset_status = %s WHERE id = %s", (status, asset_id))

    def delete(self, asset_id: int) -> bool:
        _, rowcount = execute("DELETE FROM assets WHERE id = %s", (asset_id,))
        return rowcount > 0

    def count_all(self) -> int:
        return fetch_one("SELECT COUNT(*) AS cnt FROM assets")["cnt"]

    def count_by_status(self, status: str) -> int:
        row = fetch_one("SELECT COUNT(*) AS cnt FROM assets WHERE asset_status = %s", (status,))
        return row["cnt"]
