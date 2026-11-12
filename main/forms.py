from django import forms
from django.contrib.auth.forms import AuthenticationForm 
from django.forms import modelformset_factory,inlineformset_factory
from .models import User,PPMPitem,Office,Itemrequest


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter your username',
        'id': 'username'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter your password',
        'id': 'password'
    }))

from django.forms import modelformset_factory
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Row, Column, Submit

class ItemForm(forms.ModelForm):
    class Meta:
        model = PPMPitem
        fields = ['masteritem',
                                                        'start_date',
                                                        'end_date',
                                                        'expected_delivery',
                                                        'remarks']
        widgets={
            'start_date':forms.DateInput(attrs={'type':'date'}),
            'end_date':forms.DateInput(attrs={'type':'date'}),
            'expected_delivery':forms.DateInput(attrs={'type':'date'}),
            'remarks':forms.Textarea(attrs={'rows':1}),
           
            }


class ItemFormSetHelper(FormHelper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.form_tag = False
        self.layout = Layout(
            Row(
                Column('ppmp', css_class='form-control'),
                Column('masteritem', css_class='form-control'),
                Column('project_type', css_class='form-control'),
                css_class='row align-items-center'
            )
        )

# Construct the ModelFormSet factory
ItemFormSet = modelformset_factory(
    PPMPitem,
    form=ItemForm,
    extra=2,
    can_delete=True
)


class ItemrequestForm(forms.ModelForm):
    class Meta:
        model=Itemrequest
        fields='__all__'
        exclude = ['requested_by', 'office', 'status', 'created_at']



class ppmpupdateform(forms.ModelForm):
    class Meta:
        model=PPMPitem
        fields='__all__'
        exclude =['user']
        widgets={
                    'start_date':forms.DateInput(attrs={'type':'date'}),
                    'end_date':forms.DateInput(attrs={'type':'date'}),
                    'expected_delivery':forms.DateInput(attrs={'type':'date'}),
                    'remarks':forms.Textarea(attrs={'rows':1}),
                    }
        labels={
            'jan':'','feb':'','mar':'','apr':'',
            'may':'','jun':'','jul':'','aug':'',
            'sep':'','oct':'','nov':'','dec':'',
            'ppmpyear':'YEAR','item_general_description':'GENERAL DESCRIPTION','item_type':'ITEM TYPE',
            'item_mode':'ITEM MODE','preprocure':'PRE-PROCUREMENT','masteritem':'ITEM DESCRIPTION'
        }
        