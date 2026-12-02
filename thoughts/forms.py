from django import forms
from .models import Node, NodeLink

class NodeForm(forms.ModelForm):
    class Meta:
        model = Node
        fields = ['title', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    # Validation: Title must not be empty or just spaces
    def clean_title(self):
        title = self.cleaned_data.get('title')
        if not title or len(title.strip()) < 3:
            raise forms.ValidationError("Title must be at least 3 characters long and cannot be empty.")
        return title

class NodeLinkForm(forms.ModelForm):
    class Meta:
        model = NodeLink
        fields = ['target_node']
        
    def __init__(self, *args, **kwargs):
        # We pop these so we can use them to filter the dropdown
        self.user = kwargs.pop('user', None)
        self.source_node = kwargs.pop('source_node', None)
        super(NodeLinkForm, self).__init__(*args, **kwargs)
        
        if self.user is not None and self.source_node is not None:
            # 1. Get nodes owned by this user
            # 2. Exclude the source node itself (can't link to itself)
            # 3. Exclude nodes that are already linked (outgoing_links)
            existing_links = self.source_node.outgoing_links.values_list('target_node_id', flat=True)
            
            self.fields['target_node'].queryset = Node.objects.filter(
                user=self.user
            ).exclude(
                pk=self.source_node.pk
            ).exclude(
                pk__in=existing_links
            )

    # Validation: Extra safety to prevent linking a node to itself
    def clean_target_node(self):
        target_node = self.cleaned_data.get('target_node')
        if self.source_node and target_node == self.source_node:
            raise forms.ValidationError("You cannot link a node to itself.")
        return target_node