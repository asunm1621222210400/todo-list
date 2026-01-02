from django.urls import path
from . import views 

urlpatterns =[
    path('', views.index, name='index'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('todo/add/', views.add_todo, name='add_todo'),
    path('todo/edit/<int:todo_id>/', views.edit_todo, name='edit_todo'),
    path('todo/delete/<int:todo_id>/', views.delete_todo, name='delete_todo'),
    path('todo/complete/<int:todo_id>/', views.mark_complete, name='mark_complete'),
    path('api/docs/', views.api_documentation, name='api_docs'),
]
    