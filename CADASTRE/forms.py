from django import forms
from django.contrib.auth.models import User
from .models import Profile
from django.core.exceptions import ValidationError

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

class ProfileUpdateForm(forms.ModelForm):
    full_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    company_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    bio = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control'}), required=False)
    profile_pic = forms.ImageField(required=False)
    address = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    State = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    phone = forms.CharField(max_length=20, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Profile
        fields = ['full_name', 'company_name', 'bio', 'profile_pic', 'address', 'State', 'phone']


class SearchForm(forms.Form):
    search_query = forms.CharField(label='Search', max_length=100)


from django import forms

class YourForm(forms.Form):
    conversion_type = forms.ChoiceField(
        label='Conversion Type',
        required=True,
        choices=[('geographic_to_utm', 'Geographic to UTM'), ('utm_to_geographic', 'UTM to Geographic')]
    )
    lat_deg = forms.DecimalField(
        label='Latitude Degrees',
        required=False,
        widget=forms.NumberInput(attrs={'placeholder': 'Degrees', 'id': 'lat_deg'})
    )
    lat_min = forms.DecimalField(
        label='Latitude Minutes',
        required=False,
        widget=forms.NumberInput(attrs={'placeholder': 'Minutes', 'id': 'lat_min'})
    )
    lon_deg = forms.DecimalField(
        label='Longitude Degrees',
        required=False,
        widget=forms.NumberInput(attrs={'placeholder': 'Degrees', 'id': 'lon_deg'})
    )
    lon_min = forms.DecimalField(
        label='Longitude Minutes',
        required=False,
        widget=forms.NumberInput(attrs={'placeholder': 'Minutes', 'id': 'lon_min'})
    )
    utm_zone = forms.IntegerField(
        label='UTM Zone',
        required=False,
        widget=forms.NumberInput(attrs={'placeholder': 'Zone', 'id': 'utm_zone'})
    )
    hemisphere = forms.ChoiceField(
        label='Hemisphere',
        required=False,
        choices=[('N', 'Northern'), ('S', 'Southern')],
        widget=forms.Select(attrs={'id': 'hemisphere'})
    )
    utm_x = forms.DecimalField(
        label='UTM X',
        required=False,
        widget=forms.NumberInput(attrs={'step': 'any', 'id': 'utm_x'})
    )
    utm_y = forms.DecimalField(
        label='UTM Y',
        required=False,
        widget=forms.NumberInput(attrs={'step': 'any', 'id': 'utm_y'})
    )

    def __init__(self, *args, **kwargs):
        super(YourForm, self).__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': 'wide-input'})


