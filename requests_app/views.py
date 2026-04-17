from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render

from .forms import RequestsFilterForm
from .models import Requests


@login_required
def requests_list(request):
    requests_queryset = (
        Requests.objects.select_related('client', 'priority', 'service', 'status')
        .order_by('-created_at', '-id')
    )

    filter_form = RequestsFilterForm(request.GET or None)
    if filter_form.is_valid():
        query = filter_form.cleaned_data['query']
        status = filter_form.cleaned_data['status']
        priority = filter_form.cleaned_data['priority']

        if query:
            requests_queryset = requests_queryset.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(client__company_name__icontains=query)
            )

        if status:
            requests_queryset = requests_queryset.filter(status=status)

        if priority:
            requests_queryset = requests_queryset.filter(priority=priority)

    paginator = Paginator(requests_queryset, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    query_params = request.GET.copy()
    query_params.pop('page', None)

    return render(
        request,
        'requests_list.html',
        {
            'filter_form': filter_form,
            'page_obj': page_obj,
            'query_string': query_params.urlencode(),
        },
    )
