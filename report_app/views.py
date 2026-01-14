
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .forms import IssueForm, ProfilePhotoForm, LoginForm, RegistrationForm
from .models import Issue, StatusUpdate
from django.contrib.auth import logout
from django.contrib.auth.models import User


@login_required
def home(request):
    profile = request.user.userprofile
    user_issues_count = Issue.objects.filter(user=request.user).count()
    total_issues_count = Issue.objects.all().count()
    
    context = {
        "profile": profile,
        "user_issues_count": user_issues_count,
        "total_issues_count": total_issues_count,
    }
    return render(request, "home.html", context)


@login_required
def profile(request):
    profile = request.user.userprofile
    issues = Issue.objects.filter(user=request.user).order_by('-created_at')
    
    # If user is admin, get list of all users
    users = None
    if profile.is_admin:
        users = User.objects.all().select_related('userprofile').order_by('-date_joined')
    
    return render(request, "profile.html", {
        "profile": profile, 
        "issues": issues,
        "users": users
    })



@login_required
def upload_photo(request):
    profile = request.user.userprofile

    if request.method == 'POST':
        form = ProfilePhotoForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfilePhotoForm(instance=profile)

    return render(request, "upload_photo.html", {"form": form})


def login_user(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            uname = form.cleaned_data['username']
            pwd = form.cleaned_data['password']
            user_type = form.cleaned_data['user_type']
            
            user = authenticate(username=uname, password=pwd)
            if user:
                # Check if user type matches
                is_admin = user.userprofile.is_admin
                
                if user_type == 'admin' and not is_admin:
                    # User selected admin but is not an admin
                    form.add_error(None, "You are not authorized as an admin.")
                    return render(request, "login.html", {"form": form})
                elif user_type == 'user' and is_admin:
                    # User selected user but is an admin
                    form.add_error(None, "Please login as admin.")
                    return render(request, "login.html", {"form": form})
                
                login(request, user)
                return redirect("home")
            else:
                form.add_error(None, "Invalid username or password.")
    else:
        form = LoginForm()
    
    return render(request, "login.html", {"form": form})


def register_user(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name']
            )
            # UserProfile is automatically created via signal
            return redirect('login')
    else:
        form = RegistrationForm()
    
    return render(request, "register.html", {"form": form})


@login_required
def update_issue(request, pk):
    if not request.user.userprofile.is_admin:
        return redirect("home")

    issue = Issue.objects.get(id=pk)

    if request.method == "POST":
        status = request.POST["status"]
        note = request.POST["note"]

        issue.status = status
        issue.save()

        StatusUpdate.objects.create(issue=issue, status=status, note=note)

        # Deduct 5 points if issue is rejected
        if status == "Rejected":
            user_profile = issue.user.userprofile
            user_profile.points -= 5
            # Ensure points don't go below 0
            if user_profile.points < 0:
                user_profile.points = 0
            user_profile.save()

        return redirect("admin_dashboard")

    return render(request, "update_issue.html", {"issue": issue})


@login_required
def admin_dashboard(request):
    if not request.user.userprofile.is_admin:
        return redirect("home")  # Block access

    issues = Issue.objects.all().order_by('-created_at')
    
    # Get all users with their profiles
    users = User.objects.all().select_related('userprofile').order_by('-date_joined')
    
    # Get statistics
    from django.db.models import Count
    pending_count = Issue.objects.filter(status='Pending').count()
    in_progress_count = Issue.objects.filter(status='In Progress').count()
    resolved_count = Issue.objects.filter(status='Completed').count()
    total_users = User.objects.count()
    admin_users = User.objects.filter(userprofile__is_admin=True).count()
    
    context = {
        "issues": issues,
        "users": users,
        "pending_count": pending_count,
        "in_progress_count": in_progress_count,
        "resolved_count": resolved_count,
        "total_users": total_users,
        "admin_users": admin_users,
    }
    return render(request, "admin_dashboard.html", context)



@login_required
def report_issue(request):
    if request.method == "POST":
        form = IssueForm(request.POST, request.FILES)
        if form.is_valid():
            issue = form.save(commit=False)
            issue.user = request.user
            issue.save()
            return redirect("issue_list")
    else:
        form = IssueForm()
    return render(request, "report_issue.html", {"form": form})

@login_required
def issue_list(request):
    issues = Issue.objects.filter(user=request.user)
    return render(request, "issue_list.html", {"issues": issues})


@login_required
def issue_detail(request, pk):
    issue = Issue.objects.get(id=pk)
    issue.refresh_from_db()
    updates = StatusUpdate.objects.filter(issue=issue).order_by('-updated_at')
    return render(request, "issue_detail.html", {"issue": issue, "updates": updates})


@login_required
def edit_profile(request):
    user = request.user

    if request.method == 'POST':
        form = EditUserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = EditUserForm(instance=user)

    return render(request, "edit_profile.html", {"form": form})



def logout_user(request):
    logout(request)
    return redirect("login")


def issue_locations(request):
    """Return all issue locations as JSON for map integration"""
    data = [
        {
            "lat": issue.latitude,
            "lng": issue.longitude,
            "category": issue.category,
            "status": issue.status,
            "location": issue.location,
            "id": issue.id
        }
        for issue in Issue.objects.all()
    ]
    return JsonResponse(data, safe=False)


def issue_timeline(request, issue_id):
    """Return timeline updates for a specific issue"""
    try:
        issue = Issue.objects.get(id=issue_id)
        # Try to get status logs, fall back to StatusUpdate if not available
        try:
            logs = issue.status_logs.all().values('status', 'note', 'updated_at')
        except:
            logs = StatusUpdate.objects.filter(issue=issue).values('status', 'note', 'updated_at')
        
        data = list(logs)
        return JsonResponse(data, safe=False)
    except Issue.DoesNotExist:
        return JsonResponse({"error": "Issue not found"}, status=404)


@login_required
def delete_user(request, user_id):
    """Delete a user (admin only)"""
    # Check if current user is admin
    if not request.user.userprofile.is_admin:
        return redirect("profile")
    
    # Cannot delete yourself
    if request.user.id == user_id:
        return redirect("profile")
    
    try:
        user_to_delete = User.objects.get(id=user_id)
        user_to_delete.delete()
    except User.DoesNotExist:
        pass
    
    return redirect("profile")
