-- Visitor Pass Management System - table definitions
-- Safe to re-run: tables use IF NOT EXISTS and default users use ON DUPLICATE KEY.

CREATE DATABASE IF NOT EXISTS visitor_pass_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE visitor_pass_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    mobile_number VARCHAR(20) NULL,
    role VARCHAR(30) NOT NULL DEFAULT 'Visitor',  -- 'Security Officer' or 'Visitor'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS passes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pass_number VARCHAR(50) NOT NULL UNIQUE,
    visitor_type VARCHAR(100) NOT NULL,
    visit_purpose VARCHAR(255) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Active',  -- Active, Inactive, Available
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS pass_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    visitor_id INT NOT NULL,
    pass_id INT NOT NULL,
    request_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Pending',  -- Pending, Under Review, Approved, Rejected, Completed
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_requests_visitor FOREIGN KEY (visitor_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_requests_pass FOREIGN KEY (pass_id) REFERENCES passes(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS pass_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL,
    pass_id INT NOT NULL,
    visitor_id INT NOT NULL,
    status VARCHAR(20) NOT NULL,
    processed_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_history_request FOREIGN KEY (request_id) REFERENCES pass_requests(id) ON DELETE CASCADE,
    CONSTRAINT fk_history_pass FOREIGN KEY (pass_id) REFERENCES passes(id) ON DELETE RESTRICT,
    CONSTRAINT fk_history_visitor FOREIGN KEY (visitor_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Default accounts (passwords are werkzeug hashes of admin123 / user123)
INSERT INTO users (name, email, password, mobile_number, role) VALUES
    ('Admin Officer', 'admin@example.com',
     'pbkdf2:sha256:1000000$myJbL4tjEMklTC8m$95eea7347ceb8981377cd7edc0d7ffc6bb5bf7fc178b9746d293953afc94de52',
     NULL, 'Security Officer')
ON DUPLICATE KEY UPDATE email = email;

INSERT INTO users (name, email, password, mobile_number, role) VALUES
    ('End User', 'end_user@example.com',
     'pbkdf2:sha256:1000000$pipPrjNB0dGNUSem$23ba6dc8eb19ddcb91d0778c56c6416c8ef5947166942e49f225caa1c36ae54b',
     NULL, 'Visitor')
ON DUPLICATE KEY UPDATE email = email;
