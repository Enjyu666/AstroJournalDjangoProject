from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView

from equipment.models import Equipment
from objects.models import CelestialObject
from observations.forms import CreateObservationForm, EditObservationForm
from observations.models import ObservationLog, ObservationImage
from observations.tasks import extract_image_metadata
from ExamProject.validators import validate_image



class ObservationListView(LoginRequiredMixin, ListView):
    model = ObservationLog
    template_name = 'observations/observation_list.html'
    context_object_name = 'observations'

    def get_queryset(self):
        return ObservationLog.objects.filter(user=self.request.user).order_by('-date_observed')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['objects'] = CelestialObject.objects.filter(observationlog__user=self.request.user).distinct().order_by('name')

        context['object_types'] = CelestialObject.ObjectTypeChoice.choices
        context['selected_types'] = self.request.GET.get('type')
        context['selected_object'] = self.request.GET.get('object', '')

        return context



class ObservationCreateView(LoginRequiredMixin, CreateView):
    model = ObservationLog
    form_class = CreateObservationForm
    template_name = 'observations/observation_form.html'
    success_url = reverse_lazy('observations:observation_list')

    def form_valid(self, form):

        images = self.request.FILES.getlist('images')

        try:
            for img in images:
                validate_image(img)
        except ValidationError as err:
            form.add_error(None, err)
            return self.form_invalid(form)

        form.instance.user = self.request.user
        response = super().form_valid(form)

        for img in images:
            observation_image = ObservationImage.objects.create(observation=self.object, image=img)
            extract_image_metadata.delay(observation_image.id)

        return response

    def get_initial(self):
        initial = super().get_initial()

        if 'pk' in self.kwargs:
            initial['celestial_object'] = get_object_or_404(
                CelestialObject,
                pk=self.kwargs['pk']
            )

        return initial

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['equipment'].queryset = Equipment.objects.filter(user=self.request.user)
        return form


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['has_equipment'] = Equipment.objects.filter(user=self.request.user).exists()

        return context



class ObservationDetailView(LoginRequiredMixin, DetailView):
    model = ObservationLog
    template_name = 'observations/observation_detail.html'
    context_object_name = 'observation'

    def get_queryset(self):
        return ObservationLog.objects.filter(user=self.request.user)



class ObservationEditView(LoginRequiredMixin, UpdateView):
    model = ObservationLog
    form_class = EditObservationForm
    template_name = 'observations/observation_form.html'
    success_url = reverse_lazy('observations:observation_list')

    def get_queryset(self):
        return ObservationLog.objects.filter(user=self.request.user)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['equipment'].queryset = Equipment.objects.filter(user=self.request.user)
        return form

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['has_equipment'] = Equipment.objects.filter(user=self.request.user).exists()

        return context

    def form_valid(self, form):

        images = self.request.FILES.getlist('images')

        try:
            for img in images:
                validate_image(img)
        except ValidationError as err:
            form.add_error(None, err)
            return self.form_invalid(form)

        response = super().form_valid(form)

        for img_pk in self.request.POST.getlist('delete_images'):
            photo = get_object_or_404(
                ObservationImage,
                pk=img_pk,
                observation=self.object
            )
            photo.image.delete(save=False)
            photo.delete()

        for img in images:
            observation_image = ObservationImage.objects.create(observation=self.object, image=img)
            extract_image_metadata.delay(observation_image.id)


        return response



class ObservationDeleteView(LoginRequiredMixin, DeleteView):
    model = ObservationLog
    template_name = 'observations/observation_confirm_delete.html'
    context_object_name = 'observation'
    success_url = reverse_lazy('observations:observation_list')

    def get_queryset(self):
        return ObservationLog.objects.filter(user=self.request.user)



class ObservationGalleryView(LoginRequiredMixin, ListView):
    model = ObservationImage
    template_name = 'observations/gallery.html'
    context_object_name = 'images'

    def get_queryset(self):
        return ObservationImage.objects.filter(
            observation__user=self.request.user
        ).select_related(
            'observation',
            'observation__celestial_object'
        ).order_by('-id')



class ObservationFilterByObjectView(LoginRequiredMixin, ListView):
    model = ObservationLog
    template_name = 'observations/observation_list.html'
    context_object_name = 'observations'

    def get_queryset(self):
        observations = ObservationLog.objects.filter(user=self.request.user)

        object_type = self.request.GET.get('type')
        object_name = self.request.GET.get('object')

        if object_type:
            observations = observations.filter(celestial_object__object_type=object_type)

        if object_name:
            observations = observations.filter(celestial_object_id=object_name)

        return observations.order_by('-date_observed')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['objects'] = CelestialObject.objects.filter(
            observationlog__user=self.request.user
        ).distinct().order_by('name')

        context['selected_type'] = self.request.GET.get('type')
        context['selected_object'] = self.request.GET.get('object')
        context['object_types'] = CelestialObject.ObjectTypeChoice.choices

        return context





