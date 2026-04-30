from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from .models import Ticket
from accounts.utils import log_audit


@login_required
def ticket_list(request):
    tickets = Ticket.objects.filter(owner=request.user).order_by('-created_at')
    return render(request, 'tickets/list.html', {'tickets': tickets})


@login_required
@require_http_methods(['GET', 'POST'])
def ticket_create(request):
    if request.method == 'POST':
        t = Ticket.objects.create(
            title       = request.POST.get('title', '')[:200],
            description = request.POST.get('description', ''),
            severity    = request.POST.get('severity', 'LOW'),
            status      = 'OPEN',
            owner       = request.user,
        )
        log_audit(request, 'CREATE_TICKET', 'ticket', t.id)
        return redirect('ticket_list')
    return render(request, 'tickets/create.html')


@login_required
def ticket_detail(request, pk):
    t = get_object_or_404(Ticket, pk=pk, owner=request.user)
    return render(request, 'tickets/detail.html', {'t': t})
