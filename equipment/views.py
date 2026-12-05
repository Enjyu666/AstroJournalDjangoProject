from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView

from equipment.forms import CreateEquipmentForm, EditEquipmentForm
from equipment.models import Equipment


class EquipmentListView(LoginRequiredMixin, ListView):
    model = Equipment
    template_name = 'equipment/equipment_list.html'
    context_object_name = 'equipment'


    def get_queryset(self):
        return Equipment.objects.filter(user=self.request.user).order_by('equipment_type')


class EquipmentCreateView(LoginRequiredMixin, CreateView):
    model = Equipment
    form_class = CreateEquipmentForm
    template_name = 'equipment/equipment_form.html'
    success_url = reverse_lazy('equipment:equipment_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)




class EquipmentDetailView(LoginRequiredMixin, DetailView):
    model = Equipment
    template_name = 'equipment/equipment_detail.html'
    context_object_name = 'equipment'

    def get_queryset(self):
        return Equipment.objects.filter(user=self.request.user)



class EquipmentEditView(LoginRequiredMixin, UpdateView):
    model = Equipment
    form_class = EditEquipmentForm
    template_name = 'equipment/equipment_form.html'
    success_url = reverse_lazy('equipment:equipment_list')

    def get_queryset(self):
        return Equipment.objects.filter(user=self.request.user)



class EquipmentDeleteView(LoginRequiredMixin, DeleteView):
    model = Equipment
    template_name = 'equipment/equipment_confirm_delete.html'
    context_object_name = 'equipment'
    success_url = reverse_lazy('equipment:equipment_list')

    def get_queryset(self):
        return Equipment.objects.filter(user=self.request.user)



class EquipmentFilterByTypeView(LoginRequiredMixin, ListView):
    model = Equipment
    template_name = 'equipment/equipment_list.html'
    context_object_name = 'equipment'

    def get_queryset(self):
        equipment_type = self.request.GET.get('type')
        equipment = Equipment.objects.filter(user=self.request.user)

        if equipment_type:
            equipment = equipment.filter(equipment_type=equipment_type)

        return equipment.order_by('equipment_type')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['selected_type'] = self.request.GET.get('type')

        return context








