# Project Planner API

A REST API built using **Python and Django** to manage users, teams, project boards, and tasks. The application supports team membership management, task status updates, board closure, and exporting project board details to a text file.

## Features

- **User Management:** Create, list, describe, and update users.
- **Team Management:** Create and update teams, manage team members, and retrieve team users.
- **Project Board Management:** Create project boards, list active boards, close completed boards, and export board details.
- **Task Management:** Create tasks, assign tasks to team members, and update task statuses.
- **JSON Storage:** Store application data in JSON files.
- **Board Export:** Generate a text file containing board information and task details.

## Tech Stack

- **Language:** Python
- **Framework:** Django
- **API Format:** JSON
- **Data Storage:** JSON files
- **Testing:** Django Test Framework

## Project Structure

```text
factwise-python/
├── project_planner/
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── planner/
│   ├── views.py
│   ├── urls.py
│   ├── services.py
│   ├── storage.py
│   └── tests.py
├── db/
│   ├── users.json
│   ├── teams.json
│   └── boards.json
├── out/
├── user_base.py
├── team_base.py
├── project_board_base.py
├── manage.py
├── requirements.txt
└── README.md
```

*Note: The structure above describes the expected project layout; individual files may vary depending on the final implementation.*

## Prerequisites

- Python 3.9 or a compatible Python version
- pip
- Visual Studio Code (recommended)
- Thunder Client or Postman for API testing

## Installation and Setup

### 1. Clone or open the project

Open the project directory in VS Code.

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

### 3. Activate the virtual environment

**macOS / Linux**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install "Django>=4.2,<5.0"
```

If a complete `requirements.txt` is available, install the listed dependencies with:

```bash
pip install -r requirements.txt
```

### 5. Run database migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

The API will be available at:

`http://127.0.0.1:8000/`

## API Endpoints

All endpoints use JSON request and response bodies unless otherwise specified.

### User APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/users/` | Create a user |
| GET | `/api/users/list/` | List users |
| POST | `/api/users/describe/` | Get user details |
| POST | `/api/users/update/` | Update user details |
| POST | `/api/users/teams/` | Get a user's teams |

### Team APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/teams/` | Create a team |
| GET | `/api/teams/list/` | List teams |
| POST | `/api/teams/describe/` | Get team details |
| POST | `/api/teams/update/` | Update team details |
| POST | `/api/teams/add_users/` | Add users to a team |
| POST | `/api/teams/remove_users/` | Remove users from a team |
| POST | `/api/teams/users/` | List team members |

### Project Board APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/boards/` | Create a project board |
| GET | `/api/boards/list/?id=TEAM_ID` | List active boards for a team |
| POST | `/api/boards/close/` | Close a board |
| POST | `/api/boards/export/` | Export board details |

### Task APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/tasks/` | Create a task |
| POST | `/api/tasks/status/` | Update a task's status |

## Example API Requests

### 1. Create a User

**POST** `/api/users/`

```json
{
  "name": "sanjay",
  "display_name": "Sanjay Gupta"
}
```

### 2. Create a Team

**POST** `/api/teams/`

```json
{
  "name": "Development Team",
  "description": "Team for project development",
  "admin": "USER_ID"
}
```

Replace `USER_ID` with an existing user's ID.

### 3. Create a Project Board

**POST** `/api/boards/`

```json
{
  "name": "Sprint 1",
  "description": "First project sprint",
  "team_id": "TEAM_ID"
}
```

Replace `TEAM_ID` with an existing team's ID.

### 4. Create a Task

**POST** `/api/tasks/`

```json
{
  "board_id": "BOARD_ID",
  "title": "Implement API",
  "description": "Test the project planner API",
  "user_id": "USER_ID"
}
```

The assigned user must belong to the board's team.

### 5. Update Task Status

**POST** `/api/tasks/status/`

```json
{
  "id": "TASK_ID",
  "status": "IN_PROGRESS"
}
```

Supported task statuses:

- `OPEN`
- `IN_PROGRESS`
- `COMPLETE`

### 6. Close a Project Board

**POST** `/api/boards/close/`

```json
{
  "id": "BOARD_ID"
}
```

A board can be closed only when all its tasks have the status `COMPLETE`.

### 7. Export a Project Board

**POST** `/api/boards/export/`

```json
{
  "id": "BOARD_ID"
}
```

The API returns the generated filename. The export is saved in the project's `out/` directory.

## Data Storage

The application stores its data in JSON files:

- `db/users.json` — User records
- `db/teams.json` — Team records and membership
- `db/boards.json` — Project boards and their tasks

Exported board reports are written to the `out/` directory.

## Testing

Run the automated tests using:

```bash
python manage.py test
```

For manual API testing, use Thunder Client in VS Code or Postman.

Verify successful responses, validation errors, team membership rules, task status changes, board exports, and board closure.

## Business Rules

- Usernames must be unique.
- Team names must be unique.
- A team must have a valid admin user.
- Duplicate team members are not allowed.
- The team admin cannot be removed as a member.
- Tasks must be assigned to users belonging to the board's team.
- Task titles must be unique within a board.
- Tasks cannot be added to a closed board.
- Only boards whose tasks are all complete can be closed.
- Task statuses must use the supported uppercase values.

## Future Enhancements

- Replace JSON file storage with a relational database.
- Add authentication and authorization.
- Add automated integration tests.
- Add API documentation using Swagger or OpenAPI.
- Introduce structured logging and improved error handling.
- Add pagination and filtering for list endpoints.

## Conclusion

The Project Planner API provides a foundation for managing users, teams, project boards, and tasks through HTTP endpoints. It demonstrates API development using Python and Django, request validation, file-based data persistence, task lifecycle management, and project report export.

## License

Add the appropriate license details if the project is distributed publicly.
