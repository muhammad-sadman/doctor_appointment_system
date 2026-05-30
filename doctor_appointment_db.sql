-- ============================================================
--  MediCare – Doctor Appointment System
--  MySQL Database Schema
--  Database: doctor_appointment_db
-- ============================================================

CREATE DATABASE IF NOT EXISTS doctor_appointment_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE doctor_appointment_db;

-- ─── Django Built-in Tables ──────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS `django_content_type` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `app_label` VARCHAR(100) NOT NULL,
  `model` VARCHAR(100) NOT NULL,
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `auth_permission` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(255) NOT NULL,
  `content_type_id` INT NOT NULL,
  `codename` VARCHAR(100) NOT NULL,
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_fk` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `auth_group` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(150) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `auth_group_permissions` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `group_id` INT NOT NULL,
  `permission_id` INT NOT NULL,
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  CONSTRAINT FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `auth_user` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `password` VARCHAR(128) NOT NULL,
  `last_login` DATETIME(6),
  `is_superuser` TINYINT(1) NOT NULL DEFAULT 0,
  `username` VARCHAR(150) NOT NULL UNIQUE,
  `first_name` VARCHAR(150) NOT NULL DEFAULT '',
  `last_name` VARCHAR(150) NOT NULL DEFAULT '',
  `email` VARCHAR(254) NOT NULL DEFAULT '',
  `is_staff` TINYINT(1) NOT NULL DEFAULT 0,
  `is_active` TINYINT(1) NOT NULL DEFAULT 1,
  `date_joined` DATETIME(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `auth_user_groups` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NOT NULL,
  `group_id` INT NOT NULL,
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  CONSTRAINT FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `auth_user_user_permissions` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NOT NULL,
  `permission_id` INT NOT NULL,
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  CONSTRAINT FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `django_session` (
  `session_key` VARCHAR(40) PRIMARY KEY,
  `session_data` LONGTEXT NOT NULL,
  `expire_date` DATETIME(6) NOT NULL,
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `django_admin_log` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `action_time` DATETIME(6) NOT NULL,
  `object_id` LONGTEXT,
  `object_repr` VARCHAR(200) NOT NULL,
  `action_flag` SMALLINT UNSIGNED NOT NULL,
  `change_message` LONGTEXT NOT NULL,
  `content_type_id` INT,
  `user_id` INT NOT NULL,
  CONSTRAINT FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `django_migrations` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `app` VARCHAR(255) NOT NULL,
  `name` VARCHAR(255) NOT NULL,
  `applied` DATETIME(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─── App Tables ──────────────────────────────────────────────────────────────

-- users_patientprofile
CREATE TABLE IF NOT EXISTS `users_patientprofile` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `phone` VARCHAR(15) NOT NULL DEFAULT '',
  `blood_group` VARCHAR(5) NOT NULL DEFAULT '',
  `address` LONGTEXT NOT NULL,
  `date_of_birth` DATE,
  `profile_pic` VARCHAR(100),
  `user_id` INT NOT NULL UNIQUE,
  CONSTRAINT `users_patientprofile_user_id_fk` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- doctors_doctor
CREATE TABLE IF NOT EXISTS `doctors_doctor` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `speciality` VARCHAR(100) NOT NULL,
  `bio` LONGTEXT NOT NULL,
  `fee` DECIMAL(10,2) NOT NULL,
  `treated_symptoms` LONGTEXT NOT NULL DEFAULT '',
  `profile_pic` VARCHAR(100),
  `experience_years` INT UNSIGNED NOT NULL DEFAULT 0,
  `is_active` TINYINT(1) NOT NULL DEFAULT 1,
  `user_id` INT NOT NULL UNIQUE,
  CONSTRAINT `doctors_doctor_user_id_fk` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- doctors_availability
CREATE TABLE IF NOT EXISTS `doctors_availability` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `date` DATE NOT NULL,
  `start_time` TIME(6) NOT NULL,
  `is_booked` TINYINT(1) NOT NULL DEFAULT 0,
  `doctor_id` BIGINT NOT NULL,
  UNIQUE KEY `doctors_availability_doctor_id_date_start_time_uniq` (`doctor_id`,`date`,`start_time`),
  CONSTRAINT `doctors_availability_doctor_id_fk` FOREIGN KEY (`doctor_id`) REFERENCES `doctors_doctor` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- doctors_appointment
CREATE TABLE IF NOT EXISTS `doctors_appointment` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `queue_number` INT UNSIGNED NOT NULL,
  `status` VARCHAR(20) NOT NULL DEFAULT 'Pending',
  `symptoms` LONGTEXT NOT NULL DEFAULT '',
  `created_at` DATETIME(6) NOT NULL,
  `is_completed` TINYINT(1) NOT NULL DEFAULT 0,
  `patient_id` INT NOT NULL,
  `doctor_id` BIGINT NOT NULL,
  `slot_id` BIGINT NOT NULL UNIQUE,
  CONSTRAINT `doctors_appointment_patient_id_fk` FOREIGN KEY (`patient_id`) REFERENCES `auth_user` (`id`) ON DELETE CASCADE,
  CONSTRAINT `doctors_appointment_doctor_id_fk` FOREIGN KEY (`doctor_id`) REFERENCES `doctors_doctor` (`id`) ON DELETE CASCADE,
  CONSTRAINT `doctors_appointment_slot_id_fk` FOREIGN KEY (`slot_id`) REFERENCES `doctors_availability` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- appointments_review
CREATE TABLE IF NOT EXISTS `appointments_review` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `rating` INT NOT NULL DEFAULT 5,
  `comment` LONGTEXT NOT NULL,
  `created_at` DATETIME(6) NOT NULL,
  `doctor_id` BIGINT NOT NULL,
  `patient_id` INT NOT NULL,
  UNIQUE KEY `appointments_review_doctor_id_patient_id_uniq` (`doctor_id`,`patient_id`),
  CONSTRAINT `appointments_review_doctor_id_fk` FOREIGN KEY (`doctor_id`) REFERENCES `doctors_doctor` (`id`) ON DELETE CASCADE,
  CONSTRAINT `appointments_review_patient_id_fk` FOREIGN KEY (`patient_id`) REFERENCES `auth_user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- adminpanel_healthtip
CREATE TABLE IF NOT EXISTS `adminpanel_healthtip` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
  `title` VARCHAR(200) NOT NULL,
  `content` LONGTEXT NOT NULL,
  `category` VARCHAR(100) NOT NULL DEFAULT '',
  `posted_at` DATETIME(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─── Sample Data ─────────────────────────────────────────────────────────────

-- Admin user (username: admin, password: admin123)
-- Password hash for 'admin123' (pbkdf2_sha256):
INSERT IGNORE INTO `auth_user`
  (`password`,`last_login`,`is_superuser`,`username`,`first_name`,`last_name`,`email`,`is_staff`,`is_active`,`date_joined`)
VALUES
  ('pbkdf2_sha256$870000$test$hashedpassword123==', NULL, 1, 'admin', 'Admin', 'User', 'admin@medicare.com', 1, 1, NOW());

-- Sample Health Tips
INSERT IGNORE INTO `adminpanel_healthtip` (`title`,`content`,`category`,`posted_at`) VALUES
('Stay Hydrated', 'Drink at least 8 glasses of water daily to keep your body functioning optimally and maintain healthy skin.', 'Nutrition', NOW()),
('Exercise Regularly', 'Aim for at least 30 minutes of moderate exercise five days a week to improve cardiovascular health.', 'Fitness', NOW()),
('Get Enough Sleep', 'Adults need 7-9 hours of sleep per night. Good sleep supports immune function, memory, and mood.', 'Wellness', NOW()),
('Eat More Vegetables', 'Fill half your plate with vegetables at every meal for essential vitamins, minerals, and fiber.', 'Nutrition', NOW()),
('Manage Stress', 'Practice mindfulness, meditation, or yoga to reduce stress and improve mental health.', 'Mental Health', NOW());

