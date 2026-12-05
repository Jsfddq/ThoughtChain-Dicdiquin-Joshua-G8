from django.db import models
from django.conf import settings


class Tag(models.Model):
    name = models.CharField(max_length=30, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Node(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='nodes')
    title = models.CharField(max_length=100)
    description = models.TextField(max_length=2000)
    tags = models.ManyToManyField(Tag, through='NodeTag', blank=True, related_name='nodes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']


class NodeTag(models.Model):
    node = models.ForeignKey(Node, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('node', 'tag')


class NodeLink(models.Model):
    source_node = models.ForeignKey(Node, on_delete=models.CASCADE, related_name='outgoing_links')
    target_node = models.ForeignKey(Node, on_delete=models.CASCADE, related_name='incoming_links')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('source_node', 'target_node')

    def __str__(self):
        return f"{self.source_node.title} -> {self.target_node.title}"


class ExportLog(models.Model):
    FORMAT_CHOICES = [
        ('txt', 'Text'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='export_logs')
    format = models.CharField(max_length=10, choices=FORMAT_CHOICES, default='txt')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.format} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"

    class Meta:
        ordering = ['-created_at']