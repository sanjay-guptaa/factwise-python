import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .services import (
    UserService,
    TeamService,
    ProjectBoardService,
    parse_json,
)

def error_response(message, status=400):
    return JsonResponse({"error": str(message)}, status=status)

user_service = UserService()
team_service = TeamService()
board_service = ProjectBoardService()
@csrf_exempt
def api_dispatch(request, service_name, action):
    endpoints = {
        ("users", "create"): ("POST", user_service.create_user),
        ("users", "list"): ("GET", user_service.list_users),
        ("users", "describe"): ("POST", user_service.describe_user),
        ("users", "update"): ("POST", user_service.update_user),
        ("users", "teams"): ("POST", user_service.get_user_teams),

        ("teams", "create"): ("POST", team_service.create_team),
        ("teams", "list"): ("GET", team_service.list_teams),
        ("teams", "describe"): ("POST", team_service.describe_team),
        ("teams", "update"): ("POST", team_service.update_team),
        ("teams", "add_users"): ("POST", team_service.add_users_to_team),
        ("teams", "remove_users"): ("POST", team_service.remove_users_from_team),
        ("teams", "users"): ("POST", team_service.list_team_users),

        ("boards", "create"): ("POST", board_service.create_board),
        ("boards", "list"): ("GET", board_service.list_boards),
        ("boards", "close"): ("POST", board_service.close_board),
        ("boards", "add_task"): ("POST", board_service.add_task),
        ("boards", "update_task_status"): (
            "POST", board_service.update_task_status
        ),
        ("boards", "export"): ("POST", board_service.export_board),
    }

    endpoint = endpoints.get((service_name, action))
    if endpoint is None:
        return error_response("Unknown endpoint.", 404)

    expected_method, handler = endpoint

    if request.method != expected_method:
        return error_response(
            f"Use {expected_method} for this endpoint.", 405
        )

    try:
        if request.method == "GET":
            if service_name == "boards":
                payload = {"id": request.GET.get("id", "")}
                result = handler(json.dumps(payload))
            else:
                result = handler()
        else:
            body = request.body.decode("utf-8")
            payload = parse_json(body)
            result = handler(json.dumps(payload))

        response_data = json.loads(result)
        return JsonResponse(
            response_data,
            safe=not isinstance(response_data, list),
        )

    except ValueError as exc:
        return error_response(str(exc), 400)
    except Exception:
        return error_response("Internal server error.", 500)
