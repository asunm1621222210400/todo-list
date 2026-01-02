from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from backend.models import TodoItem

def index(request):
    return render(request, 'index.html')

def login_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'login.html', {'form': form})

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    
    return render(request, 'register.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('index')

@login_required
def dashboard(request):
    todos_list = TodoItem.objects.filter(user=request.user)
    
    # Filtering
    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')
    search_query = request.GET.get('search', '')
    
    if status_filter:
        todos_list = todos_list.filter(status=status_filter)
    if priority_filter:
        todos_list = todos_list.filter(priority=priority_filter)
    if search_query:
        todos_list = todos_list.filter(
            Q(title__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(todos_list, 10)  # 10 items per page
    page_number = request.GET.get('page')
    todos = paginator.get_page(page_number)
    
    context = {
        'todos': todos,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'search_query': search_query,
    }
    return render(request, 'dashboard.html', context)

@login_required
def add_todo(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        priority = request.POST.get('priority', 'MEDIUM')
        due_date = request.POST.get('due_date', '')
        
        if not title:
            messages.error(request, 'Title is required.')
            return render(request, 'todo_form.html')
        
        todo = TodoItem.objects.create(
            user=request.user,
            title=title,
            description=description,
            priority=priority,
            due_date=due_date if due_date else None
        )
        messages.success(request, 'Todo item created successfully!')
        return redirect('dashboard')
    
    return render(request, 'todo_form.html')

@login_required
def edit_todo(request, todo_id):

    todo = get_object_or_404(TodoItem, id=todo_id, user=request.user)
    
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        priority = request.POST.get('priority', 'MEDIUM')
        status = request.POST.get('status', 'PENDING')
        due_date = request.POST.get('due_date', '')
        
        if not title:
            messages.error(request, 'Title is required.')
            return render(request, 'todo_form.html', {'todo': todo})
        
        todo.title = title
        todo.description = description
        todo.priority = priority
        todo.status = status
        todo.due_date = due_date if due_date else None
        todo.save()
        
        messages.success(request, 'Todo item updated successfully!')
        return redirect('dashboard')
    
    return render(request, 'todo_form.html', {'todo': todo})

@login_required
def delete_todo(request, todo_id):
    todo = get_object_or_404(TodoItem, id=todo_id, user=request.user)
    
    if request.method == 'POST':
        todo.delete()
        messages.success(request, 'Todo item deleted successfully!')
        return redirect('dashboard')
    
    return render(request, 'confirm_delete.html', {'todo': todo})

@login_required
def mark_complete(request, todo_id):
    todo = get_object_or_404(TodoItem, id=todo_id, user=request.user)
    todo.status = 'COMPLETED'
    todo.save()
    messages.success(request, 'Todo marked as completed!')
    return redirect('dashboard')

def api_documentation(request):
    return render(request, 'api_docs.html')

