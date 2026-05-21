from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'tasks', views.TaskViewSet, basename='task')

urlpatterns = [
    path('api/', include(router.urls)),
    path('api/register/', views.register, name='register'),
    path('api/login/', views.login_view, name='login'),
    path('', views.index, name='index'),
]