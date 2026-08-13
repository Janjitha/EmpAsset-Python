from config.db_config import execute, fetch_all, fetch_one

_REQ_SELECT = """
    SELECT r.*, u.username AS employee_username, a.asset_name AS asset_name
    FROM asset_requests r
    JOIN users u ON r.employee_id = u.id
    JOIN assets a ON r.asset_id = a.id
"""

class AssetRequestModel:
    def create(self, employee_id: int, asset_id: int, reason: str) -> int:
        last_id, _ = execute(
            "INSERT INTO asset_requests (employee_id, asset_id, reason) VALUES (%s, %s, %s)",
            (employee_id, asset_id, reason),
        )
        return last_id

    def get_by_id(self, request_id: int):
        return fetch_one(_REQ_SELECT + " WHERE r.id = %s", (request_id,))

    def list_all(self):
        return fetch_all(_REQ_SELECT + " ORDER BY r.id")

    def list_by_employee(self, employee_id: int):
        return fetch_all(_REQ_SELECT + " WHERE r.employee_id = %s ORDER BY r.id", (employee_id,))

    def update_status(self, request_id: int, status: str) -> None:
        execute("UPDATE asset_requests SET request_status = %s WHERE id = %s",(status, request_id),)

    def count_pending(self) -> int:
        row = fetch_one("SELECT COUNT(*) AS cnt FROM asset_requests WHERE request_status = 'PENDING'")
        return row["cnt"]
