from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.views.decorators.http import require_POST

from .forms import CustomUserCreationForm, InternshipRequestForm
from .models import CustomUser, InternshipRequest


def get_role(user):
    if user.is_superuser or user.groups.filter(name='Admin').exists():
        return 'Admin'
    if user.groups.filter(name='Lecturer').exists():
        return 'Lecturer'
    if user.groups.filter(name='Student').exists():
        return 'Student'
    return 'No role'


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


# Challenge C: role-based dashboard
@login_required
def dashboard(request):
    role = get_role(request.user)
    context = {'role': role}

    if role == 'Student':
        my_requests = request.user.internship_requests.order_by('-created_at')
        context['my_requests'] = my_requests[:5]
        context['my_count'] = my_requests.count()
    elif role == 'Lecturer':
        context['pending_count'] = InternshipRequest.objects.filter(status='pending').count()
    elif role == 'Admin':
        context['user_count'] = CustomUser.objects.count()
        context['request_count'] = InternshipRequest.objects.count()
        context['pending_count'] = InternshipRequest.objects.filter(status='pending').count()

    return render(request, 'accounts/dashboard.html', context)


@login_required
def lecturer_dashboard(request):
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied
    return render(request, 'accounts/lecturer_dashboard.html')


# Challenge A: profile page
@login_required
def profile(request):
    return render(request, 'accounts/profile.html', {'role': get_role(request.user)})


# Challenge B: registration page
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            messages.success(request, "Account created. You can now log in.")
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})


# Challenge D: student creates a request
@login_required
def request_create(request):
    if get_role(request.user) != 'Student':
        raise PermissionDenied
    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)
        if form.is_valid():
            internship = form.save(commit=False)
            internship.student = request.user
            internship.save()
            messages.success(request, "Internship request submitted.")
            return redirect('my_requests')
    else:
        form = InternshipRequestForm()
    return render(request, 'accounts/request_form.html', {'form': form})


@login_required
def my_requests(request):
    if get_role(request.user) != 'Student':
        raise PermissionDenied
    items = request.user.internship_requests.order_by('-created_at')
    return render(request, 'accounts/my_requests.html', {'requests_list': items})


# Challenge D: lecturer review
@login_required
def review_queue(request):
    if get_role(request.user) not in ('Lecturer', 'Admin'):
        raise PermissionDenied
    items = InternshipRequest.objects.select_related('student').order_by('-created_at')
    return render(request, 'accounts/review_queue.html', {'requests_list': items})


@login_required
@require_POST
def review_action(request, pk, action):
    if get_role(request.user) not in ('Lecturer', 'Admin'):
        raise PermissionDenied
    if action not in ('approve', 'reject'):
        raise PermissionDenied
    item = get_object_or_404(InternshipRequest, pk=pk)
    item.status = 'approved' if action == 'approve' else 'rejected'
    item.save()
    messages.success(request, f"Request {item.status}.")
    return redirect('review_queue')