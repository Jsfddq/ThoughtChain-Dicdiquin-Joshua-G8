from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.generic import UpdateView
from django.urls import reverse_lazy
from .forms import CustomUserCreationForm
from .models import CustomUser
from django.contrib.auth import logout as auth_logout

@login_required
def logout_view(request):
    auth_logout(request)
    return redirect('/login/?splash=1')

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def dashboard_redirect(request):
    from thoughts.models import Node, NodeLink
    total_nodes = Node.objects.filter(user=request.user).count()
    from django.db.models import Q
    active_links = NodeLink.objects.filter(Q(source_node__user=request.user) | Q(target_node__user=request.user)).distinct().count()
    recent_nodes = Node.objects.filter(user=request.user).order_by('-created_at')[:3]
    context = {'total_nodes': total_nodes, 'active_links': active_links, 'recent_nodes': recent_nodes}
    if request.user.role == 'admin' or request.user.is_staff or request.user.is_superuser:
        system_total_nodes = Node.objects.count()
        system_active_links = NodeLink.objects.count()
        total_members = CustomUser.objects.count()
        recent_system_nodes = Node.objects.select_related('user').order_by('-created_at')[:4]
        from django.db.models import Count
        members = CustomUser.objects.annotate(node_count=Count('nodes'))
        context.update({
            'system_total_nodes': system_total_nodes,
            'system_active_links': system_active_links,
            'total_members': total_members,
            'recent_system_nodes': recent_system_nodes,
            'members': members,
        })
        return render(request, 'accounts/admin_dashboard.html', context)
    return render(request, 'accounts/member_dashboard.html', context)

@login_required
def profile(request):
    from thoughts.models import Node, NodeLink
    from django.db.models import Q
    node_count = Node.objects.filter(user=request.user).count()
    active_links = NodeLink.objects.filter(Q(source_node__user=request.user) | Q(target_node__user=request.user)).distinct().count()
    return render(request, 'accounts/profile.html', {'node_count': node_count, 'active_links': active_links})

class ProfileUpdateView(UpdateView):
    model = CustomUser
    fields = ['username', 'email']
    template_name = 'accounts/profile_edit.html'
    success_url = reverse_lazy('profile')

    def get_object(self, queryset=None):
        return self.request.user