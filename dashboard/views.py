
import logging

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q, Count
from django.shortcuts import render, redirect, get_object_or_404

from tickets.models import Ticket
from .forms import TicketForm, TicketStatusForm
from ai_service.services import GeminiService


logger = logging.getLogger(__name__)


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    error = None

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        error = 'Usuario o contraseña incorrectos.'

    return render(
        request,
        'dashboard/login.html',
        {'error': error}
    )


@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)

    return redirect('login')


@login_required
def dashboard_view(request):
    user = request.user

    if user.role == 'ADMIN':
        tickets = Ticket.objects.all()
    else:
        tickets = Ticket.objects.filter(
            Q(created_by=user) | Q(assigned_to=user)
        ).distinct()

    statistics = tickets.aggregate(
        total_tickets=Count('id'),
        open_tickets=Count(
            'id',
            filter=Q(status='OPEN')
        ),
        in_progress_tickets=Count(
            'id',
            filter=Q(status='IN_PROGRESS')
        ),
        resolved_tickets=Count(
            'id',
            filter=Q(status='RESOLVED')
        )
    )

    recent_tickets = tickets.select_related(
        'created_by',
        'assigned_to'
    ).order_by('-created_at', '-id')[:10]

    context = {
        **statistics,
        'recent_tickets': recent_tickets,
        'is_admin': user.role == 'ADMIN',
    }

    return render(
        request,
        'dashboard/index.html',
        context
    )


@login_required
def create_ticket_view(request):
    if request.method == 'POST':
        form = TicketForm(request.POST, user=request.user)

        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.created_by = request.user

            if request.user.role != 'ADMIN':
                ticket.assigned_to = request.user

            ticket.save()

            try:
                service = GeminiService()
                analysis = service.analyze_ticket(
                    ticket.title,
                    ticket.description
                )

                ticket.category = analysis['category']
                ticket.priority = analysis['priority']
                ticket.ai_summary = analysis['summary']
                ticket.ai_recommendation = analysis['recommendation']

                ticket.save(update_fields=[
                    'category',
                    'priority',
                    'ai_summary',
                    'ai_recommendation',
                    'updated_at',
                ])

            except Exception:
                logger.exception(
                    'No fue posible analizar el ticket %s con Gemini.',
                    ticket.id
                )

            return redirect('dashboard')

    else:
        form = TicketForm(user=request.user)

    return render(
        request,
        'dashboard/create_ticket.html',
        {'form': form}
    )


@login_required
def edit_ticket_view(request, ticket_id):
    user = request.user

    if user.role == 'ADMIN':
        queryset = Ticket.objects.select_related(
            'created_by',
            'assigned_to'
        )
    else:
        queryset = Ticket.objects.filter(
            created_by=user
        ).select_related(
            'created_by',
            'assigned_to'
        )

    ticket = get_object_or_404(queryset, id=ticket_id)

    if request.method == 'POST':
        form = TicketForm(
            request.POST,
            instance=ticket,
            user=user
        )

        if form.is_valid():
            form.save()
            return redirect('ticket_detail', ticket_id=ticket.id)

    else:
        form = TicketForm(
            instance=ticket,
            user=user
        )

    return render(
        request,
        'dashboard/edit_ticket.html',
        {
            'form': form,
            'ticket': ticket,
        }
    )


@login_required
def ticket_detail_view(request, ticket_id):
    user = request.user

    if user.role == 'ADMIN':
        queryset = Ticket.objects.select_related(
            'created_by',
            'assigned_to'
        )
    else:
        queryset = Ticket.objects.filter(
            Q(created_by=user) | Q(assigned_to=user)
        ).select_related(
            'created_by',
            'assigned_to'
        )

    ticket = get_object_or_404(queryset, id=ticket_id)

    if request.method == 'POST':
        if user.role != 'ADMIN':
            raise PermissionDenied

        status_form = TicketStatusForm(
            request.POST,
            instance=ticket
        )

        if status_form.is_valid():
            status_form.save()
            return redirect('ticket_detail', ticket_id=ticket.id)

    else:
        status_form = (
            TicketStatusForm(instance=ticket)
            if user.role == 'ADMIN'
            else None
        )

    return render(
        request,
        'dashboard/ticket_detail.html',
        {
            'ticket': ticket,
            'status_form': status_form,
            'is_admin': user.role == 'ADMIN',
        }
    )


@login_required
def delete_ticket_view(request, ticket_id):
    if request.method != 'POST':
        raise PermissionDenied

    user = request.user

    if user.role == 'ADMIN':
        queryset = Ticket.objects.all()
    else:
        queryset = Ticket.objects.filter(created_by=user)

    ticket = get_object_or_404(queryset, id=ticket_id)

    ticket.delete()

    return redirect('dashboard')
