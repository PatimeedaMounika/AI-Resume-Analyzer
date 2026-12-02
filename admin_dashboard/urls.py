
from django.urls import path
from . import views

app_name = 'admin_dashboard'

urlpatterns = [

    path(
        '',
        views.admin_dashboard_view,
        name='home'
    ),

    path(
        'users/',
        views.user_list,
        name='users'
    ),

path(
    'delete-user/<int:user_id>/',
    views.delete_user,
    name='delete_user'
),
]
