-- Run this once in MySQL before starting the program
CREATE DATABASE IF NOT EXISTS gym_db;
USE gym_db;

CREATE TABLE IF NOT EXISTS members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    member_name VARCHAR(50) NOT NULL,
    mobile VARCHAR(15),
    email VARCHAR(50),
    age INT,
    plan VARCHAR(20),
    joining_date DATE
);

CREATE TABLE IF NOT EXISTS plans (
    plan_id INT AUTO_INCREMENT PRIMARY KEY,
    plan_name VARCHAR(30) NOT NULL,
    duration INT,
    fees INT
);

CREATE TABLE IF NOT EXISTS trainers (
    trainer_id INT AUTO_INCREMENT PRIMARY KEY,
    trainer_name VARCHAR(50) NOT NULL,
    mobile VARCHAR(15),
    email VARCHAR(50),
    speciality VARCHAR(30),
    joining_date DATE
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    paid VARCHAR(3),
    paid_by VARCHAR(20),
    FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE
);
