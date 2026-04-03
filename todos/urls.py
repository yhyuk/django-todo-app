"""
URL Configuration for Todos API

Django Best Practice:
- Router를 사용한 자동 URL 생성
- 명확한 엔드포인트 구조
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .apis import TodoViewSet

# DRF Router
router = DefaultRouter()
router.register(r'', TodoViewSet, basename='todo')

urlpatterns = [
    path('', include(router.urls)),
]
