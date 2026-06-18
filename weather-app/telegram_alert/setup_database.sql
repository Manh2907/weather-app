
CREATE DATABASE IF NOT EXISTS flood_monitoring
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE flood_monitoring;

CREATE TABLE IF NOT EXISTS water_level_readings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  station_id VARCHAR(50) DEFAULT NULL,
  measured_at DATETIME NOT NULL,
  water_level DECIMAL(6,3) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_measured_at ON water_level_readings (measured_at);

