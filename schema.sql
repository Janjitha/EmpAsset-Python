-- Asset Management System (AMS) - MySQL schema
-- Applied automatically on startup by config/db_config.py (init_db()).
-- Safe to re-run: every statement uses IF NOT EXISTS.

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT chk_users_role CHECK (role IN ('ADMIN', 'EMPLOYEE'))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(150) NOT NULL UNIQUE,
    description VARCHAR(500)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS assets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    asset_name VARCHAR(150) NOT NULL,
    asset_model VARCHAR(150),
    serial_number VARCHAR(150),
    asset_status VARCHAR(20) NOT NULL DEFAULT 'AVAILABLE',
    manufacturing_date DATE NULL,
    expiry_date DATE NULL,
    asset_value DECIMAL(12, 2),
    category_id INT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT chk_assets_status
        CHECK (asset_status IN ('AVAILABLE', 'ALLOCATED', 'UNDER_SERVICE')),
    FOREIGN KEY (category_id) REFERENCES categories (id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS asset_allocations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL,
    asset_id INT NOT NULL,
    allocated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    returned_at TIMESTAMP NULL,
    returned TINYINT(1) NOT NULL DEFAULT 0,
    FOREIGN KEY (employee_id) REFERENCES users (id),
    FOREIGN KEY (asset_id) REFERENCES assets (id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS asset_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reason VARCHAR(500),
    request_status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    employee_id INT NOT NULL,
    asset_id INT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT chk_requests_status
        CHECK (request_status IN ('PENDING', 'APPROVED', 'REJECTED')),
    FOREIGN KEY (employee_id) REFERENCES users (id),
    FOREIGN KEY (asset_id) REFERENCES assets (id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS service_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    issue_description VARCHAR(1000),
    issue_type VARCHAR(100),
    service_status VARCHAR(20) NOT NULL DEFAULT 'OPEN',
    employee_id INT NOT NULL,
    asset_id INT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT chk_service_status
        CHECK (service_status IN ('OPEN', 'IN_PROGRESS', 'RESOLVED')),
    FOREIGN KEY (employee_id) REFERENCES users (id),
    FOREIGN KEY (asset_id) REFERENCES assets (id)
) ENGINE=InnoDB;
