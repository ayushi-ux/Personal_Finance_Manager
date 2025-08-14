

from tkinter import Widget
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.hashers import make_password
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.contrib.auth import get_user_model
from .models import Transaction
from .forms import TransactionForm
from Finance_app import models

User = get_user_model()  # ✅ Use custom user model

@login_required
def dashboard(request):
   
    return render(request, 'Finance_app/dashboard.html')

# def register(request):
#     if request.method == 'POST':
#         username = request.POST['username']
#         contact = request.POST['contact']
#         password = make_password(request.POST['password'])

#         if User.objects.filter(username=username).exists():
#             return render(request, 'Finance_app/register.html', {'error': 'Username already exists'})

#         user = User.objects.create(username=username, password=password)
#         user.save()
#         return redirect('login')
#     return render(request, 'Finance_app/register.html')


#--14-08-25
from django.contrib.auth import get_user_model
User = get_user_model()

def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        User.objects.create_user(username=username, password=password)
        return redirect('login')
    return render(request, 'Finance_app/register.html')



def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'Finance_app/login.html', {'error': 'Invalid credentials'})
    return render(request, 'Finance_app/login.html')



from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth import logout

# Dummy data for now — replace with DB queries later
# @login_required
# def dashboard(request):
#     transactions = Transaction.objects.all().order_by('-date')
#     return render(request, 'Finance_app/dashboard.html', {'transactions': transactions})


# def dashboard(request):
#     transactions = Transaction.objects.all().order_by('-date')
#     total_income = sum(t.amount for t in transactions if t.type == 'income')
#     total_expense = sum(t.amount for t in transactions if t.type == 'expense')

#     return render(request, 'Finance_app/dashboard.html', {
#         'transactions': transactions,
#         'total_income': total_income,
#         'total_expense': total_expense,
#     })


@login_required
def dashboard(request):
    user = request.user  # The logged-in CustomUser
    transactions = Transaction.objects.filter(user=user).order_by('-date')  # Only this user's transactions

    total_income = sum(t.amount for t in transactions if t.type == 'income')
    total_expense = sum(t.amount for t in transactions if t.type == 'expense')
    current_balance = total_income - total_expense
    
    return render(request, 'Finance_app/dashboard.html', {
        'transactions': transactions,
        'total_income': total_income,
        'total_expense': total_expense,
        'current_balance': current_balance,  # ✅ Add this line
    })


# def add_transaction(request):
#     if request.method == 'POST':
#         form = TransactionForm(request.POST)
#         if form.is_valid():
#             form.save()
#             return redirect('dashboard')
#     else:
#         form = TransactionForm()
#     return render(request, 'Finance_app/add_transaction.html', {'form': form})


@login_required
def add_transaction(request):
    if request.method == 'POST':
        type = request.POST['type']
        category = request.POST['category']
        amount = request.POST['amount']
        description = request.POST['description']
        date = request.POST['date']

        Transaction.objects.create(
            user=request.user,  # 🔑 link to the logged-in user
            type=type,
            category=category,
            amount=amount,
            description=description,
            date=date
        )

        return redirect('dashboard')

    return render(request, 'Finance_app/add_transaction.html')

def update_transaction(request, pk):
    # transaction = get_object_or_404(Transaction, pk=pk)
    transaction = Transaction.objects.get(pk=pk, user=request.user)
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = TransactionForm(instance=transaction)
    return render(request, 'Finance_app/add_transaction.html', {'form': form})

def delete_transaction(request, pk):
    transaction = Transaction.objects.get(pk=pk, user=request.user)
    if request.method == 'POST':
        transaction.delete()
        return redirect('dashboard')
    return render(request, 'Finance_app/delete_transaction.html', {'transaction': transaction})

def logout_view(request):
    logout(request)
    return redirect('login')


# from django.shortcuts import render
# from django.db.models import Sum
# from .models import Transaction
# import datetime

# def financial_reports(request):
#     user = request.user
#     today = datetime.date.today()
#     current_year = today.year
#     current_month = today.month

#     # Monthly Report
#     monthly_transactions = Transaction.objects.filter(
#         user=user,
#         date__year=current_year,
#         date__month=current_month
#     )
#     monthly_income = monthly_transactions.filter(type='income').aggregate(total=Sum('amount'))['total'] or 0
#     monthly_expenses = monthly_transactions.filter(type='expense').aggregate(total=Sum('amount'))['total'] or 0
#     monthly_savings = monthly_income - monthly_expenses

#     # Yearly Report
#     yearly_transactions = Transaction.objects.filter(
#         user=user,
#         date__year=current_year
#     )
#     yearly_income = yearly_transactions.filter(type='income').aggregate(total=Sum('amount'))['total'] or 0
#     yearly_expenses = yearly_transactions.filter(type='expense').aggregate(total=Sum('amount'))['total'] or 0
#     yearly_savings = yearly_income - yearly_expenses

#     context = {
#         "current_month": today.strftime("%B"),  # "August"
#         "current_year": current_year,
#         "monthly_income": monthly_income,
#         "monthly_expenses": monthly_expenses,
#         "monthly_savings": monthly_savings,
#         "yearly_income": yearly_income,
#         "yearly_expenses": yearly_expenses,
#         "yearly_savings": yearly_savings,
#     }
#     return render(request, "finance_app/reports.html", context)


from django.shortcuts import render
from django.db.models import Sum, Q
from django.db.models.functions import ExtractMonth, ExtractYear
import calendar
from .models import Transaction

def financial_reports(request):
    user = request.user

    # Monthly grouped data
    monthly_data = (
        Transaction.objects.filter(user=user)
        .annotate(year=ExtractYear('date'), month=ExtractMonth('date'))
        .values('year', 'month')
        .annotate(
            income=Sum('amount', filter=Q(type='income')),
            expenses=Sum('amount', filter=Q(type='expense'))
        )
        .order_by('-year', '-month')
    )

    # Add calculated savings and month names
    for data in monthly_data:
        data['savings'] = (data['income'] or 0) - (data['expenses'] or 0)
        data['month_name'] = calendar.month_name[data['month']]

    # Yearly grouped data
    yearly_data = (
        Transaction.objects.filter(user=user)
        .annotate(year=ExtractYear('date'))
        .values('year')
        .annotate(
            income=Sum('amount', filter=Q(type='income')),
            expenses=Sum('amount', filter=Q(type='expense'))
        )
        .order_by('-year')
    )

    for data in yearly_data:
        data['savings'] = (data['income'] or 0) - (data['expenses'] or 0)

    return render(request, "finance_app/reports.html", {
        "monthly_data": monthly_data,
        "yearly_data": yearly_data
    })





