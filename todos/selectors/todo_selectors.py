"""
Todo Selectors

Django Best Practice:
- Read 전용 로직 분리
- 복잡한 쿼리를 메서드로 추상화
- View에서는 단순 호출만

Selector vs Service:
- Selector: Read (조회)
- Service: Write (생성, 수정, 삭제)

왜 Selector인가?
- CQRS 패턴의 Query 부분
- 읽기 로직이 명확해짐
- 성능 최적화에 유리 (캐싱, 인덱스 등)
"""
from django.db.models import QuerySet, Q, Count, Case, When
from django.contrib.auth.models import User

from todos.models import Todo


class TodoSelectors:
    """
    Todo 조회 로직

    Python/Django 방식:
    - Static method 사용
    - Manager와 함께 사용
    - 복잡한 필터링, 정렬, 집계
    """

    @staticmethod
    def get_user_todos(user: User) -> QuerySet[Todo]:
        """
        사용자의 모든 Todo 조회

        Args:
            user: 사용자

        Returns:
            Todo QuerySet
        """
        return Todo.objects.for_user(user).with_user()

    @staticmethod
    def get_todo_by_id(todo_id: int, user: User) -> Todo:
        """
        ID로 Todo 조회 (권한 확인 포함)

        Args:
            todo_id: Todo ID
            user: 사용자

        Returns:
            Todo 객체

        Raises:
            Todo.DoesNotExist: Todo가 없거나 권한 없음
        """
        return Todo.objects.get(id=todo_id, user=user)

    @staticmethod
    def get_active_todos(user: User) -> QuerySet[Todo]:
        """
        미완료 Todo 목록

        Args:
            user: 사용자

        Returns:
            미완료 Todo QuerySet
        """
        return Todo.objects.for_user(user).active().with_user()

    @staticmethod
    def get_completed_todos(user: User) -> QuerySet[Todo]:
        """
        완료된 Todo 목록

        Args:
            user: 사용자

        Returns:
            완료 Todo QuerySet
        """
        return Todo.objects.for_user(user).completed().with_user()

    @staticmethod
    def get_overdue_todos(user: User) -> QuerySet[Todo]:
        """
        마감일이 지난 Todo 목록

        Args:
            user: 사용자

        Returns:
            초과 Todo QuerySet
        """
        return Todo.objects.for_user(user).overdue().with_user()

    @staticmethod
    def get_high_priority_todos(user: User) -> QuerySet[Todo]:
        """
        높은 우선순위 Todo 목록

        Args:
            user: 사용자

        Returns:
            높은 우선순위 Todo QuerySet
        """
        return Todo.objects.for_user(user).high_priority().ordered_by_priority()

    @staticmethod
    def get_due_soon_todos(user: User, days: int = 3) -> QuerySet[Todo]:
        """
        곧 마감되는 Todo 목록

        Args:
            user: 사용자
            days: 기준 일수

        Returns:
            곧 마감되는 Todo QuerySet
        """
        return Todo.objects.for_user(user).due_soon(days).ordered_by_priority()

    @staticmethod
    def search_todos(user: User, query: str) -> QuerySet[Todo]:
        """
        Todo 검색 (제목, 설명)

        Args:
            user: 사용자
            query: 검색어

        Returns:
            검색 결과 QuerySet
        """
        return Todo.objects.for_user(user).filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        ).with_user()

    @staticmethod
    def filter_todos(
        user: User,
        completed: bool = None,
        priority: int = None,
        search: str = None
    ) -> QuerySet[Todo]:
        """
        Todo 필터링 (복합 조건)

        Args:
            user: 사용자
            completed: 완료 여부
            priority: 우선순위
            search: 검색어

        Returns:
            필터링된 QuerySet
        """
        queryset = Todo.objects.for_user(user)

        if completed is not None:
            queryset = queryset.filter(completed=completed)

        if priority is not None:
            queryset = queryset.filter(priority=priority)

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            )

        return queryset.with_user()

    @staticmethod
    def get_statistics(user: User) -> dict:
        """
        사용자의 Todo 통계

        Args:
            user: 사용자

        Returns:
            통계 딕셔너리
        """
        # Manager의 메서드 활용
        return Todo.objects.statistics_for_user(user)

    @staticmethod
    def get_priority_distribution(user: User) -> dict:
        """
        우선순위별 분포

        Args:
            user: 사용자

        Returns:
            우선순위별 개수
        """
        queryset = Todo.objects.for_user(user)
        distribution = queryset.values('priority').annotate(
            count=Count('id')
        ).order_by('priority')

        result = {
            'low': 0,
            'medium': 0,
            'high': 0,
            'urgent': 0,
        }

        priority_map = {
            Todo.Priority.LOW: 'low',
            Todo.Priority.MEDIUM: 'medium',
            Todo.Priority.HIGH: 'high',
            Todo.Priority.URGENT: 'urgent',
        }

        for item in distribution:
            key = priority_map.get(item['priority'])
            if key:
                result[key] = item['count']

        return result

    @staticmethod
    def get_dashboard_summary(user: User) -> dict:
        """
        대시보드용 요약 정보

        Args:
            user: 사용자

        Returns:
            대시보드 데이터
        """
        stats = TodoSelectors.get_statistics(user)
        distribution = TodoSelectors.get_priority_distribution(user)
        overdue_count = Todo.objects.for_user(user).overdue().count()
        due_soon_count = Todo.objects.for_user(user).due_soon().count()

        return {
            **stats,
            'priority_distribution': distribution,
            'overdue_count': overdue_count,
            'due_soon_count': due_soon_count,
        }
