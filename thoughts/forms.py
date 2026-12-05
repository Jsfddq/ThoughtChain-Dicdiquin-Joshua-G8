from django import forms
from .models import Node, NodeLink, Tag


class NodeForm(forms.ModelForm):
    tags = forms.CharField(
        required=False,
        help_text="Enter up to 5 tags, separated by commas (e.g., work, personal, ideas)",
        widget=forms.TextInput(attrs={
            'placeholder': 'work, personal, ideas, ...',
            'maxlength': 200
        })
    )

    class Meta:
        model = Node
        fields = ['title', 'description', 'tags']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            existing_tags = ', '.join(self.instance.tags.values_list('name', flat=True))
            self.fields['tags'].initial = existing_tags

    def clean_title(self):
        title = self.cleaned_data.get('title')
        if not title or len(title.strip()) < 3:
            raise forms.ValidationError("Title must be at least 3 characters long and cannot be empty.")
        return title

    def clean_tags(self):
        tags_input = self.cleaned_data.get('tags', '')
        if tags_input:
            tag_names = [tag.strip().lower() for tag in tags_input.split(',') if tag.strip()]
            if len(tag_names) > 5:
                raise forms.ValidationError("You can add a maximum of 5 tags.")
            for tag_name in tag_names:
                if len(tag_name) > 30:
                    raise forms.ValidationError(f"Tag '{tag_name}' is too long (max 30 characters).")
                if not tag_name.replace('-', '').replace('_', '').isalnum():
                    raise forms.ValidationError(f"Tag '{tag_name}' can only contain letters, numbers, hyphens, and underscores.")
        return tags_input

    def save(self, commit=True):
        node = super().save(commit=False)
        if commit:
            node.save()
            self._save_tags(node)
        return node

    def _save_tags(self, node):
        tags_input = self.cleaned_data.get('tags', '')
        tag_names = [tag.strip().lower() for tag in tags_input.split(',') if tag.strip()]
        
        # Clear existing tags
        node.tags.clear()
        
        # Add new tags
        for tag_name in tag_names:
            tag, _ = Tag.objects.get_or_create(name=tag_name)
            node.tags.add(tag)


class NodeLinkForm(forms.ModelForm):
    class Meta:
        model = NodeLink
        fields = ['target_node']
        
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        self.source_node = kwargs.pop('source_node', None)
        super(NodeLinkForm, self).__init__(*args, **kwargs)
        
        if self.user is not None and self.source_node is not None:
            existing_links = self.source_node.outgoing_links.values_list('target_node_id', flat=True)
            
            self.fields['target_node'].queryset = Node.objects.filter(
                user=self.user
            ).exclude(
                pk=self.source_node.pk
            ).exclude(
                pk__in=existing_links
            )

    def clean_target_node(self):
        target_node = self.cleaned_data.get('target_node')
        if self.source_node and target_node == self.source_node:
            raise forms.ValidationError("You cannot link a node to itself.")
        return target_node