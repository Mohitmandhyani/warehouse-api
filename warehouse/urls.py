from django.urls import path
from . import views
from .auth_views import login_view

urlpatterns = [
    path("login/", login_view, name="login"),
    path("map/", views.warehouse_map, name="warehouse-map"),
    path("load/", views.load_pallet, name="load-pallet"),
    path("unload/", views.unload_pallet, name="unload-pallet"),
    path("shuttle/", views.shuttle_status, name="shuttle-status"),
    path("history/", views.operation_history, name="operation-history"),
    path("occupancy-history/", views.occupancy_history, name="occupancy-history"),
    path("users/", views.user_management, name="user-management"),
]