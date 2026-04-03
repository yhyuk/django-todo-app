from django.contrib import admin
from django.utils.html import format_html
from .models import Todo


@admin.register(Todo)
class TodoAdmin(admin.ModelAdmin):
    """
    Todo Admin 설정

    Spring에는 없는 Django만의 강력한 기능!
    별도 Admin 페이지 구현 없이 자동으로 관리 인터페이스 생성
    """

    # 목록 화면에 표시할 필드
    list_display = [
        'id',
        'title',
        'priority_badge',
        'completed_badge',
        'user',
        'due_date',
        'created_at',
    ]

    # 필터 사이드바
    list_filter = [
        'completed',
        'priority',
        'created_at',
        'due_date',
    ]

    # 검색 필드
    search_fields = [
        'title',
        'description',
        'user__username',
    ]

    # 상세 페이지 필드 그룹화
    fieldsets = (
        ('기본 정보', {
            'fields': ('title', 'description', 'user')
        }),
        ('상태 및 우선순위', {
            'fields': ('completed', 'priority', 'due_date')
        }),
        ('타임스탬프', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),  # 접을 수 있는 섹션
        }),
    )

    # 읽기 전용 필드
    readonly_fields = ['created_at', 'updated_at']

    # 기본 정렬
    ordering = ['-created_at']

    # 페이지당 항목 수
    list_per_page = 20

    # 날짜 계층 네비게이션
    date_hierarchy = 'created_at'

    # 액션 위치
    actions_on_top = True
    actions_on_bottom = False

    # 커스텀 메서드: 우선순위 배지
    @admin.display(description='우선순위', ordering='priority')
    def priority_badge(self, obj):
        """우선순위를 색상 배지로 표시"""
        colors = {
            1: '#28a745',  # 낮음 - 초록
            2: '#17a2b8',  # 보통 - 청록
            3: '#ffc107',  # 높음 - 노랑
            4: '#dc3545',  # 긴급 - 빨강
        }
        color = colors.get(obj.priority, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_priority_display()
        )

    # 커스텀 메서드: 완료 상태 배지
    @admin.display(description='상태', ordering='completed', boolean=True)
    def completed_badge(self, obj):
        """완료 상태를 배지로 표시"""
        return obj.completed

    # 커스텀 Admin 액션: 선택한 항목들을 완료로 표시
    @admin.action(description='선택한 할 일을 완료로 표시')
    def mark_as_completed(self, request, queryset):
        updated = queryset.update(completed=True)
        self.message_user(request, f'{updated}개의 할 일이 완료로 표시되었습니다.')

    # 커스텀 Admin 액션: 선택한 항목들을 미완료로 표시
    @admin.action(description='선택한 할 일을 미완료로 표시')
    def mark_as_incomplete(self, request, queryset):
        updated = queryset.update(completed=False)
        self.message_user(request, f'{updated}개의 할 일이 미완료로 표시되었습니다.')

    # 액션 목록에 추가
    actions = [mark_as_completed, mark_as_incomplete]

    # QuerySet 최적화 (N+1 문제 방지)
    def get_queryset(self, request):
        """
        select_related로 ForeignKey 조인 최적화
        Spring의 fetch join과 유사
        """
        qs = super().get_queryset(request)
        return qs.select_related('user')

    # 새 객체 생성 시 기본값 설정
    def save_model(self, request, obj, form, change):
        """새로 생성하는 경우 현재 사용자를 자동으로 설정"""
        if not change:  # 새로 생성하는 경우
            if not obj.user_id:
                obj.user = request.user
        super().save_model(request, obj, form, change)
