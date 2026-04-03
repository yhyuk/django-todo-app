"""
API Views

Django Best Practice:
- View는 얇게 (Thin Controllers)
- HTTP 요청/응답 처리만
- 비즈니스 로직은 Service/Selector에 위임

Python/Django 방식:
- ViewSet 사용 (DRF)
- Service/Selector 조합
- 명확한 책임 분리
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from django.core.exceptions import ValidationError

from todos.models import Todo
from todos.services import TodoService
from todos.selectors import TodoSelectors
from .serializers import (
    TodoListSerializer,
    TodoDetailSerializer,
    TodoCreateSerializer,
    TodoUpdateSerializer,
    TodoStatisticsSerializer,
    TodoBulkActionSerializer,
)


class TodoViewSet(viewsets.ViewSet):
    """
    Todo API ViewSet

    Django Best Practice:
    - ViewSet은 HTTP 레이어만 담당
    - 비즈니스 로직은 Service/Selector로
    - 간결하고 읽기 쉬운 코드

    역할:
    1. 요청 데이터 검증 (Serializer)
    2. Service/Selector 호출
    3. 응답 생성
    """

    permission_classes = [IsAuthenticated]

    def list(self, request):
        """
        Todo 목록 조회

        GET /api/todos/
        """
        # Selector로 데이터 조회
        todos = TodoSelectors.get_user_todos(request.user)

        # 필터링 (QueryString 파라미터)
        completed = request.query_params.get('completed')
        priority = request.query_params.get('priority')
        search = request.query_params.get('search')

        if completed is not None or priority is not None or search:
            todos = TodoSelectors.filter_todos(
                user=request.user,
                completed=completed.lower() == 'true' if completed else None,
                priority=int(priority) if priority else None,
                search=search
            )

        # Serializer로 변환
        serializer = TodoListSerializer(todos, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        """
        Todo 상세 조회

        GET /api/todos/{id}/
        """
        try:
            # Selector로 조회
            todo = TodoSelectors.get_todo_by_id(pk, request.user)
            # Serializer로 변환
            serializer = TodoDetailSerializer(todo)
            return Response(serializer.data)
        except Todo.DoesNotExist:
            return Response(
                {'detail': '할 일을 찾을 수 없습니다.'},
                status=status.HTTP_404_NOT_FOUND
            )

    def create(self, request):
        """
        Todo 생성

        POST /api/todos/
        """
        # 요청 데이터 검증
        serializer = TodoCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            # Service로 생성
            todo = TodoService.create_todo(
                user=request.user,
                **serializer.validated_data
            )
            # 응답
            response_serializer = TodoDetailSerializer(todo)
            return Response(
                response_serializer.data,
                status=status.HTTP_201_CREATED
            )
        except ValidationError as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    def update(self, request, pk=None):
        """
        Todo 수정 (전체)

        PUT /api/todos/{id}/
        """
        # 요청 데이터 검증
        serializer = TodoUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            # Service로 수정
            todo = TodoService.update_todo(
                todo_id=pk,
                user=request.user,
                **serializer.validated_data
            )
            # 응답
            response_serializer = TodoDetailSerializer(todo)
            return Response(response_serializer.data)
        except Todo.DoesNotExist:
            return Response(
                {'detail': '할 일을 찾을 수 없습니다.'},
                status=status.HTTP_404_NOT_FOUND
            )
        except ValidationError as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    def partial_update(self, request, pk=None):
        """
        Todo 수정 (부분)

        PATCH /api/todos/{id}/
        """
        # 요청 데이터 검증 (partial=True)
        serializer = TodoUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        try:
            # Service로 수정
            todo = TodoService.update_todo(
                todo_id=pk,
                user=request.user,
                **serializer.validated_data
            )
            # 응답
            response_serializer = TodoDetailSerializer(todo)
            return Response(response_serializer.data)
        except Todo.DoesNotExist:
            return Response(
                {'detail': '할 일을 찾을 수 없습니다.'},
                status=status.HTTP_404_NOT_FOUND
            )
        except ValidationError as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    def destroy(self, request, pk=None):
        """
        Todo 삭제

        DELETE /api/todos/{id}/
        """
        try:
            # Service로 삭제
            TodoService.delete_todo(pk, request.user)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Todo.DoesNotExist:
            return Response(
                {'detail': '할 일을 찾을 수 없습니다.'},
                status=status.HTTP_404_NOT_FOUND
            )

    # 커스텀 액션들
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """
        완료 처리

        POST /api/todos/{id}/complete/
        """
        try:
            todo = TodoService.complete_todo(pk, request.user)
            serializer = TodoDetailSerializer(todo)
            return Response(serializer.data)
        except Todo.DoesNotExist:
            return Response(
                {'detail': '할 일을 찾을 수 없습니다.'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'])
    def incomplete(self, request, pk=None):
        """
        미완료 처리

        POST /api/todos/{id}/incomplete/
        """
        try:
            todo = TodoService.incomplete_todo(pk, request.user)
            serializer = TodoDetailSerializer(todo)
            return Response(serializer.data)
        except Todo.DoesNotExist:
            return Response(
                {'detail': '할 일을 찾을 수 없습니다.'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['get'])
    def completed(self, request):
        """
        완료된 Todo 목록

        GET /api/todos/completed/
        """
        todos = TodoSelectors.get_completed_todos(request.user)
        serializer = TodoListSerializer(todos, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def pending(self, request):
        """
        미완료 Todo 목록

        GET /api/todos/pending/
        """
        todos = TodoSelectors.get_active_todos(request.user)
        serializer = TodoListSerializer(todos, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """
        초과 Todo 목록

        GET /api/todos/overdue/
        """
        todos = TodoSelectors.get_overdue_todos(request.user)
        serializer = TodoListSerializer(todos, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        통계 정보

        GET /api/todos/statistics/
        """
        # Selector로 통계 조회
        stats = TodoSelectors.get_statistics(request.user)
        serializer = TodoStatisticsSerializer(stats)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """
        대시보드 요약

        GET /api/todos/dashboard/
        """
        dashboard_data = TodoSelectors.get_dashboard_summary(request.user)
        return Response(dashboard_data)

    @action(detail=False, methods=['post'])
    def bulk_complete(self, request):
        """
        일괄 완료

        POST /api/todos/bulk_complete/
        Body: { "todo_ids": [1, 2, 3] }
        """
        serializer = TodoBulkActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        updated_count = TodoService.bulk_complete(
            serializer.validated_data['todo_ids'],
            request.user
        )

        return Response({
            'updated': updated_count,
            'message': f'{updated_count}개의 할 일이 완료되었습니다.'
        })

    @action(detail=False, methods=['post'])
    def bulk_delete(self, request):
        """
        일괄 삭제

        POST /api/todos/bulk_delete/
        Body: { "todo_ids": [1, 2, 3] }
        """
        serializer = TodoBulkActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        deleted_count = TodoService.bulk_delete(
            serializer.validated_data['todo_ids'],
            request.user
        )

        return Response({
            'deleted': deleted_count,
            'message': f'{deleted_count}개의 할 일이 삭제되었습니다.'
        })
