# Project Information

## Project Name

TaskFlow Pro

## Project Type

Responsive web-based to-do list and task management application

## Language Used

- Python for backend logic
- HTML for page structure
- CSS for design and responsiveness

## Framework Used

- Flask

## Database Used

- MongoDB

## Libraries Used

- `Flask`
- `pymongo`
- `python-dotenv`
- `mongomock`
- `waitress`

## Platform Used

- Web application platform
- Local Windows environment
- MongoDB database platform

## Server Used

- Flask development server during development
- Waitress for stable local serving

## Short Description Of The Project

TaskFlow Pro is a modern to-do list web app that allows users to manage daily tasks in a more structured and professional way. Users can create tasks, set priority levels, choose categories, add descriptions, assign due dates, search tasks, filter them, update them, and delete them.

## How It Works

- The browser sends a request to the Flask application.
- Flask processes the request and talks to MongoDB.
- MongoDB stores and returns task data.
- Flask sends the updated data to the HTML template.
- The page is rendered with CSS styling and shown to the user.

## Features

- Add tasks
- Edit tasks
- Delete tasks
- Mark tasks complete
- Mark tasks active again
- Add due dates
- Set task priority
- Assign categories
- Search tasks
- Filter by status, category, and priority
- View task statistics
- Responsive design for desktop and mobile

## Important Files

- `app.py` for backend logic
- `serve.py` for stable serving
- `templates/index.html` for UI
- `static/css/style.css` for design
- `requirements.txt` for dependencies
