from config.db_config import execute, fetch_all, fetch_one

class UserModel:
    def create(self, username: str, hashed_password: str, role: str) -> int:
        last_id, _ = execute(
            "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
            (username, hashed_password, role),
        )
        return last_id

    def get_by_id(self, user_id: int):
        return fetch_one("SELECT * FROM users WHERE id = %s", (user_id,))

    def get_by_username(self, username: str):
        return fetch_one("SELECT * FROM users WHERE username = %s", (username,))

    def list_all(self, role: str = None):
        if role:
            return fetch_all("SELECT * FROM users WHERE role = %s ORDER BY id", (role,))
        return fetch_all("SELECT * FROM users ORDER BY id")

    def update_password(self, user_id: int, hashed_password: str) -> None:
        execute(
            "UPDATE users SET password = %s WHERE id = %s",
            (hashed_password, user_id),
        )

    def delete(self, user_id: int) -> bool:
        _, rowcount = execute("DELETE FROM users WHERE id = %s", (user_id,))
        return rowcount > 0
