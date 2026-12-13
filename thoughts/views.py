from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from .models import Node, NodeLink, Tag, ExportLog
from .forms import NodeForm, NodeLinkForm


@login_required
def node_list(request):
    show_all = request.GET.get('filter') == 'all'
    search_query = request.GET.get('search', '').strip()
    sort_by = request.GET.get('sort', 'date')

    if request.user.role == 'admin' and show_all:
        nodes = Node.objects.all().prefetch_related('tags', 'user')
        view_mode = 'all'
    else:
        nodes = Node.objects.filter(user=request.user).prefetch_related('tags')
        view_mode = 'mine'

    if search_query:
        nodes = nodes.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(tags__name__icontains=search_query)
        ).distinct()

    if sort_by == 'tag':
        nodes = nodes.order_by('tags__name', '-updated_at')
    else:
        nodes = nodes.order_by('-updated_at')

    chain_map = _build_chain_map(nodes)

    import json
    nodes_data = [{'id': n.pk, 'title': n.title, 'content': n.description} for n in nodes]
    links_data = [{'source': l.source_node_id, 'target': l.target_node_id} for l in NodeLink.objects.filter(source_node__in=nodes, target_node__in=nodes)]

    return render(request, 'thoughts/node_list.html', {
        'nodes': nodes,
        'view_mode': view_mode,
        'search_query': search_query,
        'sort_by': sort_by,
        'chain_map': chain_map,
        'nodes_json': json.dumps(nodes_data),
        'links_json': json.dumps(links_data),
    })


def _build_chain_map(nodes):
    node_dict = {node.pk: node for node in nodes}
    links = NodeLink.objects.filter(
        source_node__in=nodes,
        target_node__in=nodes
    ).select_related('source_node', 'target_node')

    outgoing = {}
    for link in links:
        outgoing.setdefault(link.source_node_id, []).append(link.target_node)

    visited = set()
    chains = []

    def build_chain(node, path):
        if node.pk in visited:
            return
        visited.add(node.pk)
        path.append(node)
        for target in outgoing.get(node.pk, []):
            build_chain(target, path)

    for node in nodes:
        if node.pk not in visited and node.pk in outgoing:
            path = []
            build_chain(node, path)
            if len(path) > 1:
                chains.append(path)

    return chains


@login_required
def node_create(request):
    if request.method == 'POST':
        form = NodeForm(request.POST)
        if form.is_valid():
            node = form.save(commit=False)
            node.user = request.user
            node.save()
            form._save_tags(node)
            messages.success(request, 'Thought node created!')
            return redirect('node_list')
    else:
        form = NodeForm()
    return render(request, 'thoughts/node_form.html', {'form': form, 'action': 'Create'})


@login_required
def node_update(request, pk):
    node = get_object_or_404(Node, pk=pk)
    readonly = node.user != request.user
    if request.method == 'POST':
        if readonly:
            raise PermissionDenied
        form = NodeForm(request.POST, instance=node)
        if form.is_valid():
            form.save()
            messages.success(request, 'Node updated!')
            return redirect('node_list')
    else:
        form = NodeForm(instance=node)
    if readonly:
        return render(request, 'thoughts/node_form.html', {'form': form, 'action': 'View', 'readonly': True, 'node': node})
    return render(request, 'thoughts/node_form.html', {'form': form, 'action': 'Update'})


@login_required
def node_delete(request, pk):
    node = get_object_or_404(Node, pk=pk)
    if node.user != request.user:
        raise PermissionDenied
    if request.method == 'POST':
        node.delete()
        messages.success(request, 'Node deleted!')
        return redirect('node_list')
    return render(request, 'thoughts/node_confirm_delete.html', {'node': node})


@login_required
def link_node(request, pk):
    source_node = get_object_or_404(Node, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = NodeLinkForm(request.POST, user=request.user, source_node=source_node)
        if form.is_valid():
            link = form.save(commit=False)
            link.source_node = source_node
            link.save()
            messages.success(request, 'Node linked successfully!')
            return redirect('node_list')
    else:
        form = NodeLinkForm(user=request.user, source_node=source_node)
        
    return render(request, 'thoughts/link_node.html', {'form': form, 'source_node': source_node})


@login_required
def export_nodes(request):
    show_all = request.GET.get('filter') == 'all'
    
    if request.user.role == 'admin' and show_all:
        nodes = Node.objects.all().prefetch_related('tags', 'user').order_by('-updated_at')
    else:
        nodes = Node.objects.filter(user=request.user).prefetch_related('tags').order_by('-updated_at')

    links = NodeLink.objects.filter(
        source_node__in=nodes,
        target_node__in=nodes
    ).select_related('source_node', 'target_node')

    lines = []
    lines.append("ThoughtChain Export")
    lines.append("=" * 50)
    lines.append(f"User: {request.user.username}")
    lines.append(f"Export Date: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"Total Nodes: {nodes.count()}")
    lines.append(f"Total Links: {links.count()}")
    lines.append("")

    lines.append("NODES")
    lines.append("-" * 50)
    for node in nodes:
        tags = ', '.join(node.tags.values_list('name', flat=True))
        lines.append(f"Title: {node.title}")
        lines.append(f"Description: {node.description}")
        if tags:
            lines.append(f"Tags: {tags}")
        lines.append(f"Created: {node.created_at.strftime('%Y-%m-%d %H:%M')}")
        lines.append(f"Updated: {node.updated_at.strftime('%Y-%m-%d %H:%M')}")
        if request.user.role == 'admin' and show_all:
            lines.append(f"Author: {node.user.username}")
        lines.append("")

    lines.append("LINKS")
    lines.append("-" * 50)
    for link in links:
        lines.append(f"{link.source_node.title} -> {link.target_node.title}")

    content = '\n'.join(lines)
    filename = f"thoughtchain_export_{__import__('datetime').datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    ExportLog.objects.create(user=request.user, format='txt')
    
    response = HttpResponse(content, content_type='text/plain')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    messages.success(request, 'Nodes exported successfully!')
    return response