from config.db_config import execute, fetch_all, fetch_one

_SR_SELECT = """
    SELECT s.*, u.username AS employee_username, a.asset_name AS asset_name
    FROM service_requests s
    JOIN users u ON s.employee_id = u.id
    JOIN assets a ON s.asset_id = a.id
"""

class ServiceRequestModel:
    def create(self, employee_id: int, asset_id: int, issue_type: str, issue_description: str) -> int:
        last_id, _ = execute(
            """INSERT INTO service_requests
               (employee_id, asset_id, issue_type, issue_description)
               VALUES (%s, %s, %s, %s)""",
            (employee_id, asset_id, issue_type, issue_description),
        )
        return last_id

    def get_by_id(self, request_id: int):
        return fetch_one(_SR_SELECT + " WHERE s.id = %s", (request_id,))

    def list_all(self):
        return fetch_all(_SR_SELECT + " ORDER BY s.id")

    def list_by_employee(self, employee_id: int):
        return fetch_all(_SR_SELECT + " WHERE s.employee_id = %s ORDER BY s.id", (employee_id,))

    def update_status(self, request_id: int, status: str) -> None:
        execute("UPDATE service_requests SET service_status = %s WHERE id = %s",(status, request_id),)

    def count_open(self) -> int:
        row = fetch_one("SELECT COUNT(*) AS cnt FROM service_requests WHERE service_status != 'RESOLVED'")
        return row["cnt"]
