"""
URL configuration for todo_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

urlpatterns = [
    # Django Admin
    path('admin/', admin.site.urls),

    # JWT 인증 엔드포인트 (Spring Security + JWT와 유사)
    path('api/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),

    # DRF Browsable API 인증 (개발용)
    path('api-auth/', include('rest_framework.urls')),

    # Todo API 엔드포인트
    path('api/todos/', include('todos.urls')),
]

# API 엔드포인트 요약:
# - POST   /api/auth/token/          JWT 토큰 발급 (로그인)
# - POST   /api/auth/token/refresh/  JWT 토큰 갱신
# - POST   /api/auth/token/verify/   JWT 토큰 검증
# - /api/todos/                       Todo CRUD 및 커스텀 액션
