from config.db_config import execute, fetch_all, fetch_one

_ALLOC_SELECT = """
    SELECT al.*, u.username AS employee_username, a.asset_name AS asset_name
    FROM asset_allocations al
    JOIN users u ON al.employee_id = u.id
    JOIN assets a ON al.asset_id = a.id
"""

class AllocationModel:
    def create(self, employee_id: int, asset_id: int) -> int:
        last_id, _ = execute(
            "INSERT INTO asset_allocations (employee_id, asset_id) VALUES (%s, %s)",
            (employee_id, asset_id),
        )
        return last_id

    def get_by_id(self, allocation_id: int):
        return fetch_one(_ALLOC_SELECT + " WHERE al.id = %s", (allocation_id,))

    def list_all(self):
        return fetch_all(_ALLOC_SELECT + " ORDER BY al.id")

    def list_by_employee(self, employee_id: int, active_only: bool = False):
        query = _ALLOC_SELECT + " WHERE al.employee_id = %s"
        if active_only:
            query += " AND al.returned = 0"
        query += " ORDER BY al.id"
        return fetch_all(query, (employee_id,))

    def mark_returned(self, allocation_id: int) -> None:
        execute(
            """UPDATE asset_allocations
               SET returned = 1, returned_at = NOW()
               WHERE id = %s""",
            (allocation_id,),
        )

    def count_active(self) -> int:
        row = fetch_one("SELECT COUNT(*) AS cnt FROM asset_allocations WHERE returned = 0")
        return row["cnt"]

    def count_active_for_employee(self, employee_id: int) -> int:
        row = fetch_one(
            "SELECT COUNT(*) AS cnt FROM asset_allocations WHERE returned = 0 AND employee_id = %s",
            (employee_id,),
        )
        return row["cnt"]