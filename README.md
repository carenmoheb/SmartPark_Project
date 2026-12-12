# SmartPark – Smart Parking Management System

SmartPark is a desktop application developed using C++, Python, CustomTkinter, SQLite, and pybind11. The project demonstrates the practical implementation of four software design patterns.

## Design Patterns

- Factory Method Pattern
- Strategy Pattern
- Observer Pattern
- Singleton Pattern

## System Features

- Driver and administrator accounts.
- Vehicle registration and removal.
- Parking space management.
- Date-based reservations and availability checking.
- Hourly, Daily, Weekly, and Monthly pricing strategies.
- Automatic cancellation of missed reservations.
- Check-in, check-out, and overstay fee calculation.
- Parking status updates and notifications.

## System Requirements

- Windows 64-bit.
- Python 3.14 (64-bit).
- Microsoft Visual C++ Build Tools.

## Installation and Setup

1. Download or clone the repository.
2. Extract the project into a folder if downloaded as a ZIP file.
3. Run `Setup_and_Run.bat` to install the required dependencies and build the C++ backend.
4. Launch the application using `Open_SmartPark.bat`.

## Database and Accounts

The database is initialized locally when the application runs. This repository does not include existing user accounts, saved login preferences, or personal parking records.

New accounts must be created before using the system. Password autofill uses Windows Credential Manager.

## Testing

The Tests folder contains C++ and Python tests covering the design patterns, backend services, database operations, and reservation scheduling.

## Project Report

The final project report is included in `SmartPark_Final_Report.pdf`. It explains the system architecture, design patterns, UML class diagrams, component interactions, and design benefits.

## GitHub Repository

https://github.com/carenmoheb/SmartPark_Project
