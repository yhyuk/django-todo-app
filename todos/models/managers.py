"""
Custom Managers for Todo model

Django Best Practice:
- QuerySet 로직을 Manager에 캡슐화
- 재사용 가능한 쿼리 메서드
- View에서 복잡한 쿼리를 숨김
"""
from django.db import models
from django.utils import timezone


class TodoQuerySet(models.QuerySet):
    """
    Custom QuerySet for chainable queries

    사용 예:
    Todo.objects.filter(user=user).active().high_priority()
    """

    def for_user(self, user):
        """특정 사용자의 Todo"""
        return self.filter(user=user)

    def active(self):
        """활성 상태 (미완료)"""
        return self.filter(completed=False)

    def completed(self):
        """완료된 Todo"""
        return self.filter(completed=True)

    def high_priority(self):
        """높은 우선순위 (높음 + 긴급)"""
        return self.filter(priority__gte=3)

    def low_priority(self):
        """낮은 우선순위"""
        return self.filter(priority=1)

    def overdue(self):
        """마감일이 지난 Todo"""
        return self.filter(
            completed=False,
            due_date__isnull=False,
            due_date__lt=timezone.now()
        )

    def due_soon(self, days=3):
        """곧 마감되는 Todo (기본 3일)"""
        future_date = timezone.now() + timezone.timedelta(days=days)
        return self.filter(
            completed=False,
            due_date__isnull=False,
            due_date__lte=future_date,
            due_date__gte=timezone.now()
        )

    def with_user(self):
        """사용자 정보 포함 (N+1 방지)"""
        return self.select_related('user')

    def ordered_by_priority(self):
        """우선순위 높은 순 정렬"""
        return self.order_by('-priority', 'due_date')


class TodoManager(models.Manager):
    """
    Custom Manager for Todo model

    Django의 핵심 패턴:
    - Model.objects.xxx() 형태로 사용
    - 복잡한 쿼리를 메서드로 추상화
    - 코드 재사용성 극대화
    """

    def get_queryset(self):
        """Custom QuerySet 사용"""
        return TodoQuerySet(self.model, using=self._db)

    # QuerySet 메서드를 Manager에 위임
    def for_user(self, user):
        return self.get_queryset().for_user(user)

    def active(self):
        return self.get_queryset().active()

    def completed(self):
        return self.get_queryset().completed()

    def high_priority(self):
        return self.get_queryset().high_priority()

    def overdue(self):
        return self.get_queryset().overdue()

    def due_soon(self, days=3):
        return self.get_queryset().due_soon(days)

    def with_user(self):
        return self.get_queryset().with_user()

    def ordered_by_priority(self):
        return self.get_queryset().ordered_by_priority()

    # 통계 메서드
    def statistics_for_user(self, user):
        """
        사용자의 Todo 통계

        Django 방식:
        - Manager에서 집계 쿼리 처리
        - View/Service에서는 단순 호출만
        """
        queryset = self.for_user(user)
        total = queryset.count()
        completed_count = queryset.completed().count()
        pending_count = queryset.active().count()
        overdue_count = queryset.overdue().count()

        return {
            'total': total,
            'completed': completed_count,
            'pending': pending_count,
            'overdue': overdue_count,
            'completion_rate': round((completed_count / total * 100), 2) if total > 0 else 0,
        }
