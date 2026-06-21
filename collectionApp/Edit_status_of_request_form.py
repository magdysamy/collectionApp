from .models import EditStatusOfRequest
from django import forms



class EditStatusOfRequestForm(forms.ModelForm):
    class Meta:
        model = EditStatusOfRequest
        fields = [  'comments'  ]

    comments = forms.CharField(
        widget=forms.Textarea(attrs={"class": "form-control" , "style": "width:400px;"}),
        required=True,
        label="Comments"
    )

    def clean_comments(self):
        Comments = self.cleaned_data.get("comments")
        if not Comments:
            raise forms.ValidationError("Comments are required.")
        return Comments