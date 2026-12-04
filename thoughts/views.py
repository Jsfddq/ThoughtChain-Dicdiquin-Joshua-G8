from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Node, NodeLink
from .forms import NodeForm, NodeLinkForm

@login_required
def node_list(request):
    # Check if the admin requested to see all nodes
    show_all = request.GET.get('filter') == 'all'
    
    if request.user.role == 'admin' and show_all:
        # Admin viewing ALL nodes in the system
        nodes = Node.objects.all().order_by('-created_at')
        view_mode = 'all'
    else:
        # Everyone viewing their OWN nodes
        nodes = Node.objects.filter(user=request.user).order_by('-created_at')
        view_mode = 'mine'
        
    return render(request, 'thoughts/node_list.html', {
        'nodes': nodes,
        'view_mode': view_mode
    })

@login_required
def node_create(request):
    if request.method == 'POST':
        form = NodeForm(request.POST)
        if form.is_valid():
            node = form.save(commit=False)
            node.user = request.user 
            node.save()
            messages.success(request, 'Thought node created!')
            return redirect('node_list')
    else:
        form = NodeForm()
    return render(request, 'thoughts/node_form.html', {'form': form, 'action': 'Create'})

@login_required
def node_update(request, pk):
    node = get_object_or_404(Node, pk=pk, user=request.user)
    if request.method == 'POST':
        form = NodeForm(request.POST, instance=node)
        if form.is_valid():
            form.save()
            messages.success(request, 'Node updated!')
            return redirect('node_list')
    else:
        form = NodeForm(instance=node)
    return render(request, 'thoughts/node_form.html', {'form': form, 'action': 'Update'})

@login_required
def node_delete(request, pk):
    node = get_object_or_404(Node, pk=pk, user=request.user)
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