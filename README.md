# SDEV-Final-Project-Group-2

## Overview

This project is a volunteer management system built with Flask and SQLAlchemy. It manages clients, trainers, gym classes, and schedules using a SQLite database.

## Features

- REST API endpoints for viewing clients, trainers, and classes
- Models for Client, Trainer, GymClass, and Schedule
- Many-to-many relationships between clients and classes
- One-to-many relationships for trainers and schedules

## Setup

1. Install dependencies:
   ```sh
   pip install -r requirements.txt
   ```
2. Run the application:
   ```sh
   python vol_app.py
   ```
   The app will start a Flask development server and initialize the database.

## API Endpoints

- `/` — Home page
- `/clients` — List all clients
- `/trainers` — List all trainers
- `/classes` — List all gym classes

## Database

The database file is `vol_app.db` and is created automatically on startup.

## Adding Data

Currently, data can be added by extending the codebase with CLI or web forms. The API endpoints only support viewing data.

## Authors

Group 2 — SDEV Final Project
