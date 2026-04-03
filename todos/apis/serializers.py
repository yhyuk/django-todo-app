"""
API Serializers

Django Best Practice:
- Serializer는 데이터 변환만 담당
- 비즈니스 로직은 Service Layer에
- 간단한 유효성 검증만 포함
"""
from rest_framework import serializers
from django.contrib.auth.models import User

from todos.models import Todo


class UserSerializer(serializers.ModelSerializer):
    """사용자 Serializer (읽기 전용)"""

    class Meta:
        model = User
        fields = ['id', 'username', 'email']
        read_only_fields = fields


class TodoListSerializer(serializers.ModelSerializer):
    """
    Todo 목록용 Serializer

    목적:
    - 목록 조회 시 필요한 최소한의 정보만
    - 성능 최적화 (불필요한 필드 제외)
    """
    user_username = serializers.CharField(source='user.username', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)

    class Meta:
        model = Todo
        fields = [
            'id',
            'title',
            'completed',
            'priority',
            'priority_display',
            'due_date',
            'user_username',
            'created_at',
        ]
        read_only_fields = fields


class TodoDetailSerializer(serializers.ModelSerializer):
    """
    Todo 상세용 Serializer

    목적:
    - 상세 조회 시 모든 정보 제공
    - 중첩된 사용자 정보 포함
    """
    user = UserSerializer(read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    is_high_priority = serializers.BooleanField(read_only=True)
    days_until_due = serializers.IntegerField(read_only=True)

    class Meta:
        model = Todo
        fields = [
            'id',
            'title',
            'description',
            'completed',
            'priority',
            'priority_display',
            'due_date',
            'user',
            'is_overdue',
            'is_high_priority',
            'days_until_due',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'user',
            'is_overdue',
            'is_high_priority',
            'days_until_due',
            'created_at',
            'updated_at',
        ]


class TodoCreateSerializer(serializers.Serializer):
    """
    Todo 생성용 Serializer

    Django Best Practice:
    - 생성/수정은 별도 Serializer
    - 비즈니스 로직은 Service로 위임
    """
    title = serializers.CharField(max_length=200, required=True)
    description = serializers.CharField(required=False, allow_blank=True, default='')
    priority = serializers.IntegerField(required=False, default=Todo.Priority.MEDIUM)
    due_date = serializers.DateTimeField(required=False, allow_null=True, default=None)

    def validate_priority(self, value):
        """우선순위 검증"""
        valid_priorities = [choice[0] for choice in Todo.Priority.choices]
        if value not in valid_priorities:
            raise serializers.ValidationError(
                f"우선순위는 {valid_priorities} 중 하나여야 합니다."
            )
        return value


class TodoUpdateSerializer(serializers.Serializer):
    """
    Todo 수정용 Serializer

    목적:
    - 수정 가능한 필드만 정의
    - 모든 필드 선택적
    """
    title = serializers.CharField(max_length=200, required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    completed = serializers.BooleanField(required=False)
    priority = serializers.IntegerField(required=False)
    due_date = serializers.DateTimeField(required=False, allow_null=True)

    def validate_priority(self, value):
        """우선순위 검증"""
        valid_priorities = [choice[0] for choice in Todo.Priority.choices]
        if value not in valid_priorities:
            raise serializers.ValidationError(
                f"우선순위는 {valid_priorities} 중 하나여야 합니다."
            )
        return value


class TodoStatisticsSerializer(serializers.Serializer):
    """통계 Serializer (응답 전용)"""
    total = serializers.IntegerField()
    completed = serializers.IntegerField()
    pending = serializers.IntegerField()
    overdue = serializers.IntegerField()
    completion_rate = serializers.FloatField()


class TodoBulkActionSerializer(serializers.Serializer):
    """일괄 작업용 Serializer"""
    todo_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        required=True
    )
