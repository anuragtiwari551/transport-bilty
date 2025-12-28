from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Auth
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Bilty
    path('list/', views.bilty_list, name='bilty_list'),
    path('add/', views.add_bilty, name='add_bilty'),
    path('edit/<int:id>/', views.edit_bilty, name='edit_bilty'),
    path('delete/<int:id>/', views.delete_bilty, name='delete_bilty'),
    path('print/<int:id>/', views.print_bilty_pdf, name='print_bilty_pdf'),
]
