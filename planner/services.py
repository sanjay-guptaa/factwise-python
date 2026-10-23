
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from user_base import UserBase
from team_base import TeamBase
from project_board_base import ProjectBoardBase
from .storage import read_data, write_data


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def make_id():
    return str(uuid.uuid4())


def parse_json(request):
    try:
        data = json.loads(request) if isinstance(request, str) else request
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError("Invalid JSON request.") from exc

    if not isinstance(data, dict):
        raise ValueError("Request must be a JSON object.")

    return data


def result(data):
    return json.dumps(data)


def text_field(data, key, limit):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} is required.")
    value = value.strip()
    if len(value) > limit:
        raise ValueError(f"{key} cannot exceed {limit} characters.")
    return value


def find(items, item_id, label):
    for item in items:
        if item.get("id") == item_id:
            return item
    raise ValueError(f"{label} not found.")


def get_id(data):
    return text_field(data, "id", 100)


class UserService(UserBase):
    def create_user(self, request):
        data = parse_json(request)
        name = text_field(data, "name", 64)
        display_name = text_field(data, "display_name", 64)
        users = read_data("users.json")

        if any(u["name"].casefold() == name.casefold() for u in users):
            raise ValueError("Username already exists.")

        user = {
            "id": make_id(),
            "name": name,
            "display_name": display_name,
            "description": "",
            "creation_time": timestamp(),
        }
        users.append(user)
        write_data("users.json", users)
        return result({"id": user["id"]})

    def list_users(self):
        return result([
            {key: user[key] for key in
             ("name", "display_name", "creation_time")}
            for user in read_data("users.json")
        ])

    def describe_user(self, request):
        data = parse_json(request)
        user = find(read_data("users.json"), get_id(data), "User")
        return result({
            "name": user["name"],
            "description": user.get("description", ""),
            "creation_time": user["creation_time"],
        })

    def update_user(self, request):
        data = parse_json(request)
        user_id = get_id(data)
        changes = data.get("user")

        if not isinstance(changes, dict):
            raise ValueError("user must be an object.")

        users = read_data("users.json")
        user = find(users, user_id, "User")

        if "name" in changes and changes["name"] != user["name"]:
            raise ValueError("Username cannot be changed.")

        if "display_name" in changes:
            user["display_name"] = text_field(changes, "display_name", 128)

        write_data("users.json", users)
        return result({"success": True})

    def get_user_teams(self, request):
        user_id = get_id(parse_json(request))
        find(read_data("users.json"), user_id, "User")
        teams = read_data("teams.json")

        return result([
            {
                "name": team["name"],
                "description": team["description"],
                "creation_time": team["creation_time"],
            }
            for team in teams
            if team["admin"] == user_id or user_id in team["members"]
        ])


class TeamService(TeamBase):
    def create_team(self, request):
        data = parse_json(request)
        name = text_field(data, "name", 64)
        description = text_field(data, "description", 128)
        admin_id = text_field(data, "admin", 100)

        find(read_data("users.json"), admin_id, "Admin user")
        teams = read_data("teams.json")

        if any(t["name"].casefold() == name.casefold() for t in teams):
            raise ValueError("Team name already exists.")

        team = {
            "id": make_id(),
            "name": name,
            "description": description,
            "admin": admin_id,
            "members": [],
            "creation_time": timestamp(),
        }
        teams.append(team)
        write_data("teams.json", teams)
        return result({"id": team["id"]})

    def list_teams(self):
        return result([
            {key: team[key] for key in
             ("name", "description", "creation_time", "admin")}
            for team in read_data("teams.json")
        ])

    def describe_team(self, request):
        team = find(
            read_data("teams.json"),
            get_id(parse_json(request)),
            "Team",
        )
        return result({
            "name": team["name"],
            "description": team["description"],
            "creation_time": team["creation_time"],
            "admin": team["admin"],
        })

    def update_team(self, request):
        data = parse_json(request)
        changes = data.get("team")
        if not isinstance(changes, dict):
            raise ValueError("team must be an object.")

        teams = read_data("teams.json")
        team = find(teams, get_id(data), "Team")

        if "name" in changes:
            name = text_field(changes, "name", 64)
            if any(t["id"] != team["id"] and
                   t["name"].casefold() == name.casefold() for t in teams):
                raise ValueError("Team name already exists.")
            team["name"] = name

        if "description" in changes:
            team["description"] = text_field(changes, "description", 128)

        if "admin" in changes:
            admin_id = text_field(changes, "admin", 100)
            find(read_data("users.json"), admin_id, "Admin user")
            team["admin"] = admin_id

        write_data("teams.json", teams)
        return result({"success": True})

    def add_users_to_team(self, request):
        data = parse_json(request)
        team_id = get_id(data)
        user_ids = data.get("users")

        if not isinstance(user_ids, list) or len(user_ids) > 50:
            raise ValueError("users must be a list of at most 50 IDs.")
        if len(set(user_ids)) != len(user_ids):
            raise ValueError("Duplicate user IDs are not allowed.")

        teams = read_data("teams.json")
        team = find(teams, team_id, "Team")
        all_users = read_data("users.json")

        for user_id in user_ids:
            if not isinstance(user_id, str):
                raise ValueError("Each user ID must be text.")
            find(all_users, user_id, "User")
            if user_id == team["admin"] or user_id in team["members"]:
                raise ValueError("User is already in the team.")

        team["members"].extend(user_ids)
        write_data("teams.json", teams)
        return result({"success": True})

    def remove_users_from_team(self, request):
        data = parse_json(request)
        user_ids = data.get("users")
        if not isinstance(user_ids, list) or len(user_ids) > 50:
            raise ValueError("users must be a list of at most 50 IDs.")

        teams = read_data("teams.json")
        team = find(teams, get_id(data), "Team")

        if team["admin"] in user_ids:
            raise ValueError("Cannot remove the team admin.")

        for user_id in user_ids:
            if user_id not in team["members"]:
                raise ValueError("User is not a member of the team.")

        team["members"] = [
            user_id for user_id in team["members"]
            if user_id not in user_ids
        ]
        write_data("teams.json", teams)
        return result({"success": True})

    def list_team_users(self, request):
        team = find(
            read_data("teams.json"),
            get_id(parse_json(request)),
            "Team",
        )
        member_ids = set(team["members"])
        member_ids.add(team["admin"])

        return result([
            {
                "id": user["id"],
                "name": user["name"],
                "display_name": user["display_name"],
            }
            for user in read_data("users.json")
            if user["id"] in member_ids
        ])


class ProjectBoardService(ProjectBoardBase):
    def create_board(self, request):
        data = parse_json(request)
        name = text_field(data, "name", 64)
        description = text_field(data, "description", 128)
        team_id = text_field(data, "team_id", 100)

        find(read_data("teams.json"), team_id, "Team")
        boards = read_data("boards.json")

        if any(b["team_id"] == team_id and
               b["name"].casefold() == name.casefold() for b in boards):
            raise ValueError("Board name already exists for this team.")

        board = {
            "id": make_id(),
            "name": name,
            "description": description,
            "team_id": team_id,
            "creation_time": data.get("creation_time") or timestamp(),
            "end_time": None,
            "status": "OPEN",
            "tasks": [],
        }
        boards.append(board)
        write_data("boards.json", boards)
        return result({"id": board["id"]})

    def close_board(self, request):
        board_id = get_id(parse_json(request))
        boards = read_data("boards.json")
        board = find(boards, board_id, "Board")

        if board["status"] == "CLOSED":
            raise ValueError("Board is already closed.")
        if any(task["status"] != "COMPLETE" for task in board["tasks"]):
            raise ValueError("All tasks must be COMPLETE before closing.")

        board["status"] = "CLOSED"
        board["end_time"] = timestamp()
        write_data("boards.json", boards)
        return result({"success": True})

    def add_task(self, request):
        data = parse_json(request)
        board_id = text_field(data, "board_id", 100)
        title = text_field(data, "title", 64)
        description = text_field(data, "description", 128)
        user_id = text_field(data, "user_id", 100)

        boards = read_data("boards.json")
        board = find(boards, board_id, "Board")
        if board["status"] != "OPEN":
            raise ValueError("Cannot add tasks to a closed board.")

        team = find(read_data("teams.json"), board["team_id"], "Team")
        if user_id != team["admin"] and user_id not in team["members"]:
            raise ValueError("Assignee must belong to the board's team.")

        if any(t["title"].casefold() == title.casefold()
               for t in board["tasks"]):
            raise ValueError("Task title already exists on this board.")

        task = {
            "id": make_id(),
            "title": title,
            "description": description,
            "user_id": user_id,
            "creation_time": data.get("creation_time") or timestamp(),
            "status": "OPEN",
        }
        board["tasks"].append(task)
        write_data("boards.json", boards)
        return result({"id": task["id"]})

    def update_task_status(self, request):
        data = parse_json(request)
        task_id = get_id(data)
        status = text_field(data, "status", 20)

        if status not in {"OPEN", "IN_PROGRESS", "COMPLETE"}:
            raise ValueError("Invalid task status.")

        boards = read_data("boards.json")
        for board in boards:
            for task in board["tasks"]:
                if task["id"] == task_id:
                    task["status"] = status
                    write_data("boards.json", boards)
                    return result({"success": True})

        raise ValueError("Task not found.")

    def list_boards(self, request):
        team_id = get_id(parse_json(request))
        find(read_data("teams.json"), team_id, "Team")
        return result([
            {"id": board["id"], "name": board["name"]}
            for board in read_data("boards.json")
            if board["team_id"] == team_id and board["status"] == "OPEN"
        ])

    def export_board(self, request):
        board_id = get_id(parse_json(request))
        board = find(read_data("boards.json"), board_id, "Board")

        output_dir = Path(__file__).resolve().parent.parent / "out"
        output_dir.mkdir(exist_ok=True)
        filename = f"board_{board_id}.txt"

        lines = [
            f"PROJECT BOARD: {board['name']}",
            "=" * 50,
            f"Description: {board['description']}",
            f"Status: {board['status']}",
            f"Created: {board['creation_time']}",
            f"Closed: {board['end_time'] or 'Not closed'}",
            "",
            "TASKS",
            "-" * 50,
        ]

        for index, task in enumerate(board["tasks"], start=1):
            lines.extend([
                f"{index}. {task['title']}",
                f"   Description: {task['description']}",
                f"   Status: {task['status']}",
                f"   Assigned user: {task['user_id']}",
                "",
            ])

        if not board["tasks"]:
            lines.append("No tasks yet.")

        (output_dir / filename).write_text(
            "\n".join(lines), encoding="utf-8"
        )
        return result({"out_file": filename})
