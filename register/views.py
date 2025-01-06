from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from .forms import UserRegisterForm
from django.contrib.auth.forms import UserCreationForm
import csv
from .forms import AuthForm
from CADASTRE.models import Profile
from .forms import UserRegisterForm
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.sites.shortcuts import get_current_site
from .tokens import account_activation_token
from django.contrib.auth.models import User
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth import get_user_model


def authenticate_view(request):
  form = AuthForm()

  if request.method == 'POST':
    form = AuthForm(request.POST)
    if form.is_valid():
      registration_number = form.cleaned_data['registration_number']
      
      valid_registration_numbers = set()
      with open('surveyors.csv', 'r') as csv_file:
        csv_reader = csv.DictReader(csv_file)
        for row in csv_reader:
          valid_registration_numbers.add(row['registration_number'])

      if registration_number in valid_registration_numbers:
        return redirect('register_with_number', registration_number=registration_number)
      else:
        messages.error(request, 'Invalid Registration Number')

  return render(request, 'authenticate.html', {'form': form})


from django.core.mail import EmailMessage

from django.contrib.sites.shortcuts import get_current_site
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from .tokens import account_activation_token  # Assuming this import exists in your project

def register_with_number(request, registration_number):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False  # Deactivate the account until email confirmation
            user.save()

            # Create a profile for the user
            Profile.objects.create(user=user)

            # Generate email with activation link
            current_site = get_current_site(request)
            mail_subject = 'Activate your account.'
            message = render_to_string('registration/activation_email.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': account_activation_token.make_token(user),
                'protocol': 'https' if request.is_secure() else 'http'
            })

            # Send HTML email
            email = EmailMessage(
                mail_subject, 
                message, 
                'ibomlandinfo@gmail.com',  # Sender email
                [user.email]
            )
            email.content_subtype = "html"  # Main part is now text/html
            email.send()

            messages.success(request, 'Please confirm your email address to complete the registration.')
            return redirect('confirm_email')
    else:
        # Get the user's name from the CSV and pre-fill the form
        surveyors_name = None
        with open('surveyors.csv', 'r') as csv_file:
            csv_reader = csv.DictReader(csv_file)
            for row in csv_reader:
                if row['registration_number'] == registration_number:
                    surveyors_name = row['surveyors_name']
                    break
        if surveyors_name:
            initial_data = {'surveyors_name': surveyors_name, 'registration_number': registration_number}
            form = UserRegisterForm(initial=initial_data)
            form.fields['surveyors_name'].widget.attrs['readonly'] = True
        else:
            messages.error(request, 'User not found or invalid registration number')
            return redirect('authenticate')

    return render(request, 'register/register.html', {'form': form})



def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = get_user_model().objects.get(pk=uid)
    except(TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and account_activation_token.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, 'Your account has been activated successfully. You can now log in.')
        return redirect('login')
    else:
        messages.error(request, 'Activation link is invalid or has expired.')
        return redirect('register')

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False  # Deactivate the account until email confirmation
            user.save()
            
            # Generate email with activation link
            current_site = get_current_site(request)
            mail_subject = 'Activate your account.'
            message = render_to_string('registration/activation_email.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': account_activation_token.make_token(user),
                'protocol': 'https' if request.is_secure() else 'http'   
            })
            send_mail(mail_subject, message, 'iniobong4428@gmail.com', [user.email])

            messages.success(request, 'Please confirm your email address to complete the registration.')
            return redirect('confirm_email')
    else:
        form = UserRegisterForm()
    return render(request, 'register/register.html', {'form': form})


def confirm_email(request):
    return render(request, 'registration/confirm_email.html')


from django.contrib.auth import authenticate, login

def loginPage(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.info(request, 'Username OR Password incorrect')

    context = {}
    return render(request, 'accounts/login.html', context)
