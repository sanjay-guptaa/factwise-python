
from django.urls import path
from .views import api_dispatch

urlpatterns = [
    path("users/", api_dispatch, {"service_name": "users", "action": "create"}),
    path("users/list/", api_dispatch, {"service_name": "users", "action": "list"}),
    path("users/describe/", api_dispatch, {"service_name": "users", "action": "describe"}),
    path("users/update/", api_dispatch, {"service_name": "users", "action": "update"}),
    path("users/teams/", api_dispatch, {"service_name": "users", "action": "teams"}),

    path("teams/", api_dispatch, {"service_name": "teams", "action": "create"}),
    path("teams/list/", api_dispatch, {"service_name": "teams", "action": "list"}),
    path("teams/describe/", api_dispatch, {"service_name": "teams", "action": "describe"}),
    path("teams/update/", api_dispatch, {"service_name": "teams", "action": "update"}),
    path("teams/add_users/", api_dispatch, {"service_name": "teams", "action": "add_users"}),
    path("teams/remove_users/", api_dispatch, {"service_name": "teams", "action": "remove_users"}),
    path("teams/users/", api_dispatch, {"service_name": "teams", "action": "users"}),

    path("boards/", api_dispatch, {"service_name": "boards", "action": "create"}),
    path("boards/list/", api_dispatch, {"service_name": "boards", "action": "list"}),
    path("boards/close/", api_dispatch, {"service_name": "boards", "action": "close"}),
    path("tasks/", api_dispatch, {"service_name": "boards", "action": "add_task"}),
    path("tasks/status/", api_dispatch, {"service_name": "boards", "action": "update_task_status"}),
    path("boards/export/", api_dispatch, {"service_name": "boards", "action": "export"}),
]
