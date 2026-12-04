from django.urls import path
from .views import (
    dashboard_view,
    create_ticket_view,
    ticket_detail_view,
    edit_ticket_view,
    delete_ticket_view,
    login_view,
    logout_view,
)

urlpatterns = [
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('', dashboard_view, name='dashboard'),
    path('tickets/create/', create_ticket_view, name='create_ticket'),
    path('tickets/<int:ticket_id>/', ticket_detail_view, name='ticket_detail'),
    path('tickets/<int:ticket_id>/edit/', edit_ticket_view, name='edit_ticket'),
    path('tickets/<int:ticket_id>/delete/', delete_ticket_view, name='delete_ticket'),
]