import calendar
from datetime import date, timedelta

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from django.utils import timezone
from django.views.generic import UpdateView, DeleteView

from objects.models import CelestialObject
from planner.forms import CreateObservationTargetForm, EditObservationTargetForm
from planner.models import ObservationTarget


@login_required()
def calendar_view(request):
    current_date = timezone.localdate()
    current_month = int(request.GET.get('month', current_date.month))
    current_year = int(request.GET.get('year', current_date.year))

    targets = ObservationTarget.objects.filter(
        user=request.user,
        scheduled_date__year=current_year,
        scheduled_date__month=current_month
    )

    month_calendar = calendar.monthcalendar(current_year, current_month)

    weekdays = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

    first_day_of_month = date(current_year, current_month, 1)
    previous_date = first_day_of_month - timedelta(days=1)
    previous_month = previous_date.month
    previous_year = previous_date.year

    last_day_of_month = date(
        current_year,
        current_month,
        calendar.monthrange(current_year, current_month)[1]
    )

    next_date = last_day_of_month + timedelta(days=1)
    next_month = next_date.month
    next_year = next_date.year

    celestial_objects = CelestialObject.objects.all()

    context = {
        'month_calendar': month_calendar,
        'current_month': current_month,
        'current_year': current_year,
        'month_name': calendar.month_name[current_month],
        'targets': targets,
        'weekdays': weekdays,
        'previous_month': previous_month,
        'previous_year': previous_year,
        'next_month': next_month,
        'next_year': next_year,
        'celestial_objects': celestial_objects,
        'today': current_date
    }

    return render(request, 'planner/calendar.html', context)


@login_required()
def create_target(request, year, month, day):
    form = CreateObservationTargetForm(request.POST or None)
    target_date = date(year, month, day)

    if target_date < timezone.localdate():
        return redirect(f'/planner/?month={month}&year={year}')

    if request.method == 'POST' and form.is_valid():
        form.instance.user = request.user
        form.instance.scheduled_date = target_date
        form.save()
        return redirect(f'/planner/?month={month}&year={year}')

    context = {
        'form': form,
        'target_date': target_date
    }

    return render(request, 'planner/create_target.html', context)



class ObservationTargetEditView(LoginRequiredMixin, UpdateView):
    model = ObservationTarget
    form_class = EditObservationTargetForm
    template_name = 'planner/edit_target.html'
    context_object_name = 'target'

    def get_queryset(self):
        return ObservationTarget.objects.filter(user=self.request.user)

    def get_success_url(self):
        return (
        f'/planner/?month={self.object.scheduled_date.month}'
        f'&year={self.object.scheduled_date.year}'
        )


class ObservationTargetDeleteView(LoginRequiredMixin, DeleteView):
    model = ObservationTarget
    template_name = 'planner/delete_target.html'
    context_object_name = 'target'

    def get_queryset(self):
        return ObservationTarget.objects.filter(user=self.request.user)

    def get_success_url(self):
        return (
            f'/planner/?month={self.object.scheduled_date.month}'
            f'&year={self.object.scheduled_date.year}'
        )



