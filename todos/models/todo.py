"""
Todo Model

Django Best Practice:
- 모델은 데이터 구조와 간단한 비즈니스 로직만
- 복잡한 로직은 Service Layer로
- QuerySet 로직은 Manager로
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

from .managers import TodoManager


class Todo(models.Model):
    """Todo 모델"""

    class Priority(models.IntegerChoices):
        """우선순위 Enum"""
        LOW = 1, '낮음'
        MEDIUM = 2, '보통'
        HIGH = 3, '높음'
        URGENT = 4, '긴급'

    # 필드
    title = models.CharField(
        max_length=200,
        verbose_name='제목'
    )
    description = models.TextField(
        blank=True,
        verbose_name='상세 설명'
    )
    completed = models.BooleanField(
        default=False,
        verbose_name='완료 여부'
    )
    priority = models.IntegerField(
        choices=Priority.choices,
        default=Priority.MEDIUM,
        verbose_name='우선순위'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='todos',
        verbose_name='작성자'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='생성일시'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='수정일시'
    )
    due_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='마감일'
    )

    # Custom Manager (Django Best Practice의 핵심!)
    objects = TodoManager()

    class Meta:
        ordering = ['-created_at']
        verbose_name = '할 일'
        verbose_name_plural = '할 일 목록'
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['completed']),
            models.Index(fields=['priority']),
        ]

    def __str__(self):
        """문자열 표현"""
        status = '완료' if self.completed else '진행중'
        return f"{self.title} ({status})"

    # 모델 메서드 - 단순한 상태 변경만
    def mark_complete(self):
        """완료 처리"""
        self.completed = True
        self.save(update_fields=['completed', 'updated_at'])

    def mark_incomplete(self):
        """미완료 처리"""
        self.completed = False
        self.save(update_fields=['completed', 'updated_at'])

    # Property - 계산된 값
    @property
    def is_overdue(self):
        """마감일 초과 여부"""
        if self.due_date and not self.completed:
            return timezone.now() > self.due_date
        return False

    @property
    def is_high_priority(self):
        """높은 우선순위 여부"""
        return self.priority >= self.Priority.HIGH

    @property
    def days_until_due(self):
        """마감까지 남은 일수"""
        if not self.due_date:
            return None
        delta = self.due_date - timezone.now()
        return delta.days
