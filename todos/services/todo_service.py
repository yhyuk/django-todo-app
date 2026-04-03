"""
Todo Service Layer

Django Best Practice:
- 비즈니스 로직을 Service로 분리
- Write 로직 (Create, Update, Delete) 담당
- Transaction 관리
- 복잡한 비즈니스 규칙 처리

왜 Service Layer인가?
- View는 HTTP 요청/응답만 처리
- Model은 데이터 구조만 정의
- Service는 비즈니스 로직을 캡슐화
- 테스트가 쉬워짐
- 재사용성 증가
"""
from django.db import transaction
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone

from todos.models import Todo


class TodoService:
    """
    Todo 비즈니스 로직 처리

    Python/Django 방식:
    - Static method 사용 (상태 없음)
    - 명확한 메서드명 (create_todo, update_todo)
    - Transaction 관리
    """

    @staticmethod
    @transaction.atomic
    def create_todo(
        user: User,
        title: str,
        description: str = '',
        priority: int = Todo.Priority.MEDIUM,
        due_date = None
    ) -> Todo:
        """
        Todo 생성

        Args:
            user: 사용자
            title: 제목
            description: 설명
            priority: 우선순위
            due_date: 마감일

        Returns:
            생성된 Todo 객체

        Raises:
            ValidationError: 유효성 검증 실패
        """
        # 비즈니스 규칙 검증
        if not title or not title.strip():
            raise ValidationError("제목은 필수입니다.")

        if due_date and due_date < timezone.now():
            raise ValidationError("마감일은 현재 시간 이후여야 합니다.")

        # Todo 생성
        todo = Todo.objects.create(
            user=user,
            title=title.strip(),
            description=description,
            priority=priority,
            due_date=due_date
        )

        # 추가 비즈니스 로직 (예: 알림, 로그, 이벤트 발행 등)
        # - 우선순위가 긴급이면 알림 발송
        # - 생성 로그 기록
        # - 통계 업데이트
        if priority == Todo.Priority.URGENT:
            # 실제로는 알림 서비스 호출
            pass

        return todo

    @staticmethod
    @transaction.atomic
    def update_todo(
        todo_id: int,
        user: User,
        **update_fields
    ) -> Todo:
        """
        Todo 수정

        Args:
            todo_id: Todo ID
            user: 사용자 (권한 확인용)
            **update_fields: 수정할 필드들

        Returns:
            수정된 Todo 객체

        Raises:
            Todo.DoesNotExist: Todo가 없거나 권한 없음
            ValidationError: 유효성 검증 실패
        """
        # Todo 조회 및 권한 확인
        todo = Todo.objects.get(id=todo_id, user=user)

        # 제목 검증
        if 'title' in update_fields:
            title = update_fields['title']
            if not title or not title.strip():
                raise ValidationError("제목은 필수입니다.")
            update_fields['title'] = title.strip()

        # 마감일 검증
        if 'due_date' in update_fields:
            due_date = update_fields['due_date']
            if due_date and due_date < timezone.now():
                raise ValidationError("마감일은 현재 시간 이후여야 합니다.")

        # 필드 업데이트
        for field, value in update_fields.items():
            setattr(todo, field, value)

        todo.save()

        return todo

    @staticmethod
    @transaction.atomic
    def delete_todo(todo_id: int, user: User) -> None:
        """
        Todo 삭제

        Args:
            todo_id: Todo ID
            user: 사용자 (권한 확인용)

        Raises:
            Todo.DoesNotExist: Todo가 없거나 권한 없음
        """
        todo = Todo.objects.get(id=todo_id, user=user)

        # 삭제 전 비즈니스 로직 (예: 로그, 통계 등)
        # - 삭제 로그 기록
        # - 관련 데이터 정리

        todo.delete()

    @staticmethod
    @transaction.atomic
    def complete_todo(todo_id: int, user: User) -> Todo:
        """
        Todo 완료 처리

        Args:
            todo_id: Todo ID
            user: 사용자

        Returns:
            완료 처리된 Todo
        """
        todo = Todo.objects.get(id=todo_id, user=user)
        todo.mark_complete()

        # 완료 시 비즈니스 로직
        # - 포인트 지급
        # - 달성률 업데이트
        # - 알림 발송

        return todo

    @staticmethod
    @transaction.atomic
    def incomplete_todo(todo_id: int, user: User) -> Todo:
        """
        Todo 미완료 처리

        Args:
            todo_id: Todo ID
            user: 사용자

        Returns:
            미완료 처리된 Todo
        """
        todo = Todo.objects.get(id=todo_id, user=user)
        todo.mark_incomplete()

        return todo

    @staticmethod
    @transaction.atomic
    def bulk_complete(todo_ids: list[int], user: User) -> int:
        """
        여러 Todo 일괄 완료

        Args:
            todo_ids: Todo ID 리스트
            user: 사용자

        Returns:
            완료 처리된 개수
        """
        updated = Todo.objects.filter(
            id__in=todo_ids,
            user=user
        ).update(completed=True)

        return updated

    @staticmethod
    @transaction.atomic
    def bulk_delete(todo_ids: list[int], user: User) -> int:
        """
        여러 Todo 일괄 삭제

        Args:
            todo_ids: Todo ID 리스트
            user: 사용자

        Returns:
            삭제된 개수
        """
        deleted, _ = Todo.objects.filter(
            id__in=todo_ids,
            user=user
        ).delete()

        return deleted
