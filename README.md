# Django TODO App

**Django Best Practice 패턴**으로 구현된 학습용 프로젝트입니다.

## 특징

- **Service Layer Pattern** - 비즈니스 로직 분리
- **Custom Manager** - QuerySet 로직 캡슐화
- **Selector Pattern** - Read 로직 분리
- **Thin Controllers** - View는 HTTP만 처리

## 프로젝트 구조

```
django-todo-app/
├── manage.py
├── todo_project/              # 프로젝트 설정
│   ├── settings.py
│   └── urls.py
├── todos/                     # Todo 앱
│   ├── models/                # 데이터 모델
│   │   ├── todo.py           # Todo 모델
│   │   └── managers.py       # Custom Manager & QuerySet
│   ├── services/              # 비즈니스 로직 (Write)
│   │   └── todo_service.py   # Create, Update, Delete 로직
│   ├── selectors/             # 조회 로직 (Read)
│   │   └── todo_selectors.py # Query, Filter, Statistics
│   ├── apis/                  # API 레이어
│   │   ├── views.py          # ViewSet (얇은 컨트롤러)
│   │   └── serializers.py    # Serializers
│   ├── admin.py              # Admin 설정
│   ├── urls.py               # URL 라우팅
│   └── tests.py              # 테스트 (21개, 100% 통과)
└── requirements.txt
```

### 레이어별 역할

| 레이어 | 역할 | 예시 |
|--------|------|------|
| **Models** | 데이터 구조, 간단한 메서드 | `todo.mark_complete()` |
| **Managers** | QuerySet 로직 | `Todo.objects.for_user(user).active()` |
| **Services** | 비즈니스 로직 (Write) | `TodoService.create_todo(...)` |
| **Selectors** | 조회 로직 (Read) | `TodoSelectors.get_statistics(user)` |
| **Views** | HTTP 요청/응답 | `Service/Selector 호출만` |

## 기술 스택

- **Python**: 3.9.6
- **Django**: 4.2.29
- **Django REST Framework**: 3.16.1
- **Django REST Framework SimpleJWT**: 5.5.1 (JWT 인증)
- **Database**: SQLite3 (개발용)

## 환경 설정

### 1. 가상환경 생성 및 활성화

```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

### 3. 데이터베이스 마이그레이션

```bash
python manage.py migrate
```

### 4. 슈퍼유저 생성 (Admin 접속용)

```bash
python manage.py createsuperuser
```

### 5. 개발 서버 실행

```bash
python manage.py runserver
```

서버가 실행되면 다음 URL로 접속할 수 있습니다:
- 메인: http://127.0.0.1:8000/
- Admin 패널: http://127.0.0.1:8000/admin/

## Spring vs Django 주요 개념 비교

| Spring Boot | Django | 설명 |
|------------|--------|------|
| application.yml | settings.py | 설정 파일 |
| @RequestMapping | urls.py | URL 라우팅 |
| @Entity | models.Model | 데이터 모델 |
| @Controller | views.py | 요청 처리 |
| @Service | (뷰에 통합) | 비즈니스 로직 |
| JPA/Hibernate | Django ORM | 데이터베이스 ORM |
| @Autowired | (거의 사용 안함) | 의존성 주입 |
| Flyway/Liquibase | migrate | 마이그레이션 |

## 유용한 Django 명령어

```bash
# 새 앱 생성
python manage.py startapp [app_name]

# 마이그레이션 파일 생성
python manage.py makemigrations

# 마이그레이션 적용
python manage.py migrate

# 슈퍼유저 생성
python manage.py createsuperuser

# 개발 서버 실행
python manage.py runserver

# Django Shell (ORM 실험용)
python manage.py shell

# 테스트 실행
python manage.py test
```

## 참고 자료
- [Django 공식 문서](https://docs.djangoproject.com/ko/)
- [Django REST Framework 공식 문서](https://www.django-rest-framework.org/)
- [Django Simple JWT](https://django-rest-framework-simplejwt.readthedocs.io/)
