# Lead Management System

This project is a full-stack Flask lead platform for the Digital Heroes Full Stack Development task. It now includes a public lead capture form, authenticated dashboard access for admin and member users, lead lifecycle management, notes, activity history, and a JSON API.

## Features
- Public lead capture form
- Admin/member authentication with permission-based access
- Lead lifecycle: status updates, assignment, notes, and activity trail
- JSON API for leads with pagination and filtering
- Cleaner structure with a service layer for reusable business logic

## Project structure
- app.py: Flask application and route definitions
- lead_service.py: database access and lead workflow logic
- templates/: HTML templates for the public pages and dashboard
- static/: CSS styles for the UI
- tests/: test suite for the core app flows

## Run locally
1. Install dependencies:
   pip install -r requirements.txt
2. Start the app:
   python app.py
3. Open http://127.0.0.1:5000/

## Default credentials
These are the two required demo logins for the assignment:
- admin / admin
- member / member

The admin account can assign leads, while the member account can update lead status and add notes.
