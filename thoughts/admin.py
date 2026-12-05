from django.contrib import admin
from .models import Node, Tag, NodeTag, NodeLink

@admin.register(Node)
class NodeAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'created_at', 'updated_at')
    list_filter = ('created_at', 'user')
    search_fields = ('title', 'description', 'user__username')
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('user',)

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(NodeTag)
class NodeTagAdmin(admin.ModelAdmin):
    list_display = ('node', 'tag')
    raw_id_fields = ('node', 'tag')

@admin.register(NodeLink)
class NodeLinkAdmin(admin.ModelAdmin):
    list_display = ('source_node', 'target_node', 'created_at')
    list_filter = ('created_at',)
    raw_id_fields = ('source_node', 'target_node')