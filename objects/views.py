from django.contrib.auth.mixins import PermissionRequiredMixin, LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView
from django.views import View

from objects.forms import CreateObjectForm, EditObjectForm
from objects.models import CelestialObject



class ObjectListView(ListView):
    model = CelestialObject
    template_name = 'objects/object_list.html'
    context_object_name = 'objects'

    def get_queryset(self):
        objects = CelestialObject.objects.all()
        object_type = self.request.GET.get('type')
        search_query = self.request.GET.get('q')

        if object_type:
            objects = objects.filter(object_type=object_type)

        if search_query:
            objects = objects.filter(name__icontains=search_query)

        return objects.order_by('name')



class ObjectCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = CelestialObject
    form_class = CreateObjectForm
    template_name = 'objects/object_form.html'
    permission_required = 'objects.add_celestialobject'
    success_url = reverse_lazy('objects:object_list')



class ObjectDetailView(DetailView):
    model = CelestialObject
    template_name = 'objects/object_detail.html'
    context_object_name = 'objects'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if self.request.user.is_authenticated:
            context['is_favourite'] = self.request.user.profile.favourite_objects.filter(
                pk=self.object.pk
            ).exists()
        else:
            context['is_favourite'] = False

        return context



class ObjectEditView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = CelestialObject
    form_class = EditObjectForm
    template_name = 'objects/object_form.html'
    permission_required = 'objects.change_celestialobject'
    success_url = reverse_lazy('objects:object_list')



class ObjectDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = CelestialObject
    template_name = 'objects/object_confirm_delete.html'
    context_object_name = 'object'
    permission_required = 'objects.delete_celestialobject'
    success_url = reverse_lazy('objects:object_list')



class FavouriteObjectView(LoginRequiredMixin, View):

    def post(self, request, pk):
        celestial_object = get_object_or_404(CelestialObject, pk=pk)
        user_profile = request.user.profile

        if user_profile.favourite_objects.filter(pk=pk).exists():
            user_profile.favourite_objects.remove(celestial_object)
        else:
            user_profile.favourite_objects.add(celestial_object)

        if request.POST.get('return_to') == 'favourites':
            return redirect('objects:favourites')

        return redirect('objects:details', pk=pk)



class FavouriteObjectsListView(LoginRequiredMixin, ListView):
    model = CelestialObject
    template_name = 'objects/favourite_objects.html'
    context_object_name = 'objects'

    def get_queryset(self):
        return self.request.user.profile.favourite_objects.all().order_by('name')




