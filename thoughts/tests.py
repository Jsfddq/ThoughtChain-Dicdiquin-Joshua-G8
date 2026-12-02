from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Node, NodeLink

User = get_user_model()

class CoreFeatureTests(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='testpassword123')
        self.user2 = User.objects.create_user(username='user2', password='testpassword123')
        self.node1 = Node.objects.create(user=self.user1, title="Test Node 1", description="Desc 1")
        self.node2 = Node.objects.create(user=self.user1, title="Test Node 2", description="Desc 2")
        self.other_node = Node.objects.create(user=self.user2, title="Other User Node", description="Desc")

    def test_create_node_valid(self):
        self.client.login(username='user1', password='testpassword123')
        response = self.client.post(reverse('node_create'), {'title': 'New Node', 'description': 'New Desc'})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Node.objects.filter(title='New Node').exists())

    def test_create_node_invalid(self):
        self.client.login(username='user1', password='testpassword123')
        response = self.client.post(reverse('node_create'), {'title': '', 'description': 'New Desc'})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Node.objects.filter(description='New Desc').exists())

    def test_node_list_login_required(self):
        response = self.client.get(reverse('node_list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_blocked_access_to_other_user_node(self):
        self.client.login(username='user2', password='testpassword123')
        response = self.client.get(reverse('node_update', args=[self.node1.pk]))
        self.assertEqual(response.status_code, 404)

    def test_view_own_nodes(self):
        self.client.login(username='user1', password='testpassword123')
        response = self.client.get(reverse('node_list'))
        self.assertContains(response, "Test Node 1")
        self.assertNotContains(response, "Other User Node")

    def test_create_link_valid(self):
        self.client.login(username='user1', password='testpassword123')
        response = self.client.post(reverse('link_node', args=[self.node1.pk]), {'target_node': self.node2.pk})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(NodeLink.objects.filter(source_node=self.node1, target_node=self.node2).exists())

    def test_prevent_duplicate_link(self):
        self.client.login(username='user1', password='testpassword123')
        NodeLink.objects.create(source_node=self.node1, target_node=self.node2)
        response = self.client.post(reverse('link_node', args=[self.node1.pk]), {'target_node': self.node2.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(NodeLink.objects.count(), 1)

    def test_delete_node(self):
        self.client.login(username='user1', password='testpassword123')
        response = self.client.post(reverse('node_delete', args=[self.node1.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Node.objects.filter(pk=self.node1.pk).exists())