# TaskFlow Pro

TaskFlow Pro is a professional to-do and task management web application built with Flask and MongoDB. It helps users create, organize, update, filter, and track tasks with a clean responsive interface.

## Project Summary

This project is a web-based task manager where users can:

- add tasks
- edit tasks
- delete tasks
- mark tasks as complete or active
- assign categories
- set priorities
- add descriptions
- set due dates
- search and filter tasks
- view dashboard statistics

The goal of the project is to provide a clean and practical task tracking system using Python on the backend and MongoDB for persistent storage.

## Technology Used

### Language

- Python
- HTML
- CSS

### Framework

- Flask

### Database

- MongoDB

### Python Libraries

- `Flask`
  Used to build the web application, handle routes, process forms, and render HTML templates.

- `pymongo`
  Used to connect Flask with MongoDB and perform database operations like insert, update, delete, and search.

- `python-dotenv`
  Used to load configuration values from environment files such as `.env`.

- `mongomock`
  Used as a fallback demo database when a real MongoDB server is not available.

- `waitress`
  Used to run the app on a more stable local production-style server.

## Platform

- Backend platform: Python + Flask
- Frontend platform: server-rendered HTML templates with CSS
- Database platform: MongoDB
- Local server platform: Waitress
- Development environment: Windows

## How The Project Works

1. The user opens the web app in the browser.
2. Flask loads the main page and fetches task data from MongoDB.
3. When the user adds a task, the form data is sent to the Flask backend.
4. Flask validates the input and stores the task in MongoDB.
5. Stored tasks are shown on the page with their title, description, category, priority, due date, and status.
6. Users can update, complete, delete, or filter tasks at any time.
7. The dashboard automatically shows task statistics like total tasks, completed tasks, overdue tasks, and completion rate.

## Main Files

- `app.py`
  Main Flask application with routes, logic, validation, filtering, and MongoDB integration.

- `serve.py`
  Runs the project using Waitress for a more stable local server.

- `start_server.bat`
  Easy Windows launcher for the app.

- `templates/base.html`
  Base HTML layout shared by pages.

- `templates/index.html`
  Main task dashboard page.

- `static/css/style.css`
  Complete styling for layout, colors, responsiveness, and UI components.

- `requirements.txt`
  List of required Python packages.

## Setup

1. Install Python.
2. Make sure MongoDB is installed and running.
3. Install project packages:

```bash
pip install -r requirements.txt
```

4. Start the application:

```bash
python serve.py
```

or on Windows:

```bash
start_server.bat
```

5. Open:

```text
http://127.0.0.1:5000
```

## Short Working Explanation

This project uses Flask to handle user requests, HTML templates to show the interface, CSS to style the UI, and MongoDB to save task data permanently. When a user performs an action such as adding or editing a task, Flask processes that request and updates the MongoDB collection, then reloads the page with the latest task data.
