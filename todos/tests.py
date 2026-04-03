from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from datetime import timedelta

from .models import Todo


class TodoModelTest(TestCase):
    """
    Todo 모델 테스트
    Spring의 @DataJpaTest와 유사
    """

    def setUp(self):
        """각 테스트 전에 실행"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_create_todo(self):
        """Todo 생성 테스트"""
        todo = Todo.objects.create(
            user=self.user,
            title='Test Todo',
            description='Test Description',
            priority=Todo.Priority.HIGH
        )
        self.assertEqual(todo.title, 'Test Todo')
        self.assertEqual(todo.description, 'Test Description')
        self.assertFalse(todo.completed)
        self.assertEqual(todo.priority, Todo.Priority.HIGH)
        self.assertEqual(todo.user, self.user)

    def test_todo_str_method(self):
        """__str__ 메서드 테스트"""
        todo = Todo.objects.create(
            user=self.user,
            title='Test Todo'
        )
        self.assertEqual(str(todo), 'Test Todo (진행중)')

        todo.completed = True
        self.assertEqual(str(todo), 'Test Todo (완료)')

    def test_mark_complete(self):
        """완료 처리 메서드 테스트"""
        todo = Todo.objects.create(
            user=self.user,
            title='Test Todo'
        )
        self.assertFalse(todo.completed)

        todo.mark_complete()
        self.assertTrue(todo.completed)

    def test_mark_incomplete(self):
        """미완료 처리 메서드 테스트"""
        todo = Todo.objects.create(
            user=self.user,
            title='Test Todo',
            completed=True
        )
        self.assertTrue(todo.completed)

        todo.mark_incomplete()
        self.assertFalse(todo.completed)

    def test_is_overdue_property(self):
        """마감일 초과 여부 테스트"""
        # 마감일이 없는 경우
        todo = Todo.objects.create(
            user=self.user,
            title='Test Todo'
        )
        self.assertFalse(todo.is_overdue)

        # 마감일이 미래인 경우
        future_date = timezone.now() + timedelta(days=1)
        todo.due_date = future_date
        todo.save()
        self.assertFalse(todo.is_overdue)

        # 마감일이 과거인 경우 (미완료)
        past_date = timezone.now() - timedelta(days=1)
        todo.due_date = past_date
        todo.save()
        self.assertTrue(todo.is_overdue)

        # 마감일이 과거여도 완료된 경우
        todo.mark_complete()
        self.assertFalse(todo.is_overdue)


class TodoAPITest(APITestCase):
    """
    Todo API 테스트
    Spring의 @WebMvcTest와 유사
    """

    def setUp(self):
        """각 테스트 전에 실행"""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        # 테스트 데이터 생성
        self.todo1 = Todo.objects.create(
            user=self.user,
            title='Todo 1',
            priority=Todo.Priority.HIGH
        )
        self.todo2 = Todo.objects.create(
            user=self.user,
            title='Todo 2',
            completed=True
        )
        self.other_todo = Todo.objects.create(
            user=self.other_user,
            title='Other Todo'
        )

    def test_list_todos(self):
        """Todo 목록 조회 테스트"""
        response = self.client.get('/api/todos/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # 자신의 Todo만

    def test_create_todo(self):
        """Todo 생성 테스트"""
        data = {
            'title': 'New Todo',
            'description': 'New Description',
            'priority': Todo.Priority.MEDIUM
        }
        response = self.client.post('/api/todos/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 4)
        self.assertEqual(response.data['title'], 'New Todo')

    def test_create_todo_without_title(self):
        """제목 없이 Todo 생성 시 실패 테스트"""
        data = {
            'description': 'No title'
        }
        response = self.client.post('/api/todos/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_todo(self):
        """Todo 상세 조회 테스트"""
        response = self.client.get(f'/api/todos/{self.todo1.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Todo 1')

    def test_cannot_access_other_user_todo(self):
        """다른 사용자의 Todo 접근 불가 테스트"""
        response = self.client.get(f'/api/todos/{self.other_todo.id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_todo(self):
        """Todo 수정 테스트"""
        data = {
            'title': 'Updated Todo',
            'completed': True
        }
        response = self.client.patch(f'/api/todos/{self.todo1.id}/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo1.refresh_from_db()
        self.assertEqual(self.todo1.title, 'Updated Todo')
        self.assertTrue(self.todo1.completed)

    def test_delete_todo(self):
        """Todo 삭제 테스트"""
        response = self.client.delete(f'/api/todos/{self.todo1.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Todo.objects.filter(user=self.user).count(), 1)

    def test_complete_action(self):
        """완료 액션 테스트"""
        response = self.client.post(f'/api/todos/{self.todo1.id}/complete/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo1.refresh_from_db()
        self.assertTrue(self.todo1.completed)

    def test_incomplete_action(self):
        """미완료 액션 테스트"""
        response = self.client.post(f'/api/todos/{self.todo2.id}/incomplete/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo2.refresh_from_db()
        self.assertFalse(self.todo2.completed)

    def test_completed_list(self):
        """완료된 목록 조회 테스트"""
        response = self.client.get('/api/todos/completed/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_pending_list(self):
        """미완료 목록 조회 테스트"""
        response = self.client.get('/api/todos/pending/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_statistics(self):
        """통계 조회 테스트"""
        response = self.client.get('/api/todos/statistics/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total'], 2)
        self.assertEqual(response.data['completed'], 1)
        self.assertEqual(response.data['pending'], 1)
        self.assertEqual(response.data['completion_rate'], 50.0)

    def test_unauthenticated_access(self):
        """인증 없이 접근 시 실패 테스트"""
        self.client.force_authenticate(user=None)
        response = self.client.get('/api/todos/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_search_todos(self):
        """Todo 검색 테스트"""
        response = self.client.get('/api/todos/?search=Todo 1')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_filter_by_completed(self):
        """완료 여부로 필터링 테스트"""
        response = self.client.get('/api/todos/?completed=true')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_filter_by_priority(self):
        """우선순위로 필터링 테스트"""
        response = self.client.get(f'/api/todos/?priority={Todo.Priority.HIGH}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
