"""Registro de movimientos y actualización indivisible de la ubicación actual."""
from django import forms
from django.contrib import messages
from django.core import signing
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views.generic import FormView, ListView

from .models import Movimiento, Obra, Ubicacion
from .views import InventarioAccessMixin


def estado_obra(obra):
    return [obra.pk, obra.espacio_id, obra.ubicacion, obra.actualizado_en.isoformat()]


class MovimientoForm(forms.Form):
    tipo = forms.ChoiceField(label='Tipo de movimiento', choices=Movimiento.Tipo.choices)
    fecha = forms.DateField(
        label='Fecha del movimiento', initial=timezone.localdate,
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
    )
    espacio_destino = forms.ModelChoiceField(
        label='Ubicación de destino del catálogo', required=False,
        queryset=Ubicacion.objects.select_related('planta__edificio'),
        empty_label='Destino externo o en texto libre',
    )
    destino_libre = forms.CharField(
        label='Ubicación de destino en texto libre', required=False, max_length=255,
        help_text='Para un taller, exposición, entidad o almacén externo. '
                  'Elige una ubicación del catálogo o escribe un destino, no ambos.',
    )
    comentarios = forms.CharField(
        label='Comentarios / razón del movimiento', required=False, max_length=10000,
        widget=forms.Textarea(attrs={'rows': 5}),
        help_text='Por orden de Alcaldía; atendiendo la solicitud de…; '
                  'por traslado a exposición; por remodelación/reforma de la ubicación original…',
    )
    estado = forms.CharField(widget=forms.HiddenInput)

    def __init__(self, *args, obra, **kwargs):
        self.obra = obra
        super().__init__(*args, **kwargs)
        self.fields['estado'].initial = signing.dumps(estado_obra(obra), salt='movimiento')
        for campo in self.fields.values():
            campo.widget.attrs['class'] = 'gch-input'

    def clean_estado(self):
        try:
            estado = signing.loads(self.cleaned_data['estado'], salt='movimiento', max_age=86400)
        except signing.BadSignature as exc:
            raise ValidationError('El formulario ha caducado. Recarga la página.') from exc
        if estado != estado_obra(self.obra):
            raise ValidationError('La obra ha cambiado. Recarga la página antes de registrar el movimiento.')
        return estado

    def clean(self):
        datos = super().clean()
        espacio = datos.get('espacio_destino')
        libre = datos.get('destino_libre', '')
        if bool(espacio) == bool(libre):
            raise ValidationError('Indica un destino del catálogo o uno en texto libre.')
        return datos


@transaction.atomic
def registrar_movimiento(*, obra_pk, usuario, datos):
    obra = Obra.objects.select_for_update().select_related('espacio__planta__edificio').get(pk=obra_pk)
    if estado_obra(obra) != datos['estado']:
        raise ValidationError('La obra ha cambiado. Recarga la página para usar el origen actual.')
    fecha = datos['fecha']
    if fecha > timezone.localdate():
        raise ValidationError('Registra movimientos realizados; la fecha no puede ser futura.')
    ultimo = obra.movimientos.first()
    if ultimo and fecha < ultimo.fecha:
        raise ValidationError('La fecha no puede ser anterior al último movimiento registrado.')
    espacio = datos['espacio_destino']
    destino = str(espacio) if espacio else datos['destino_libre']
    origen = obra.ubicacion_actual or 'Sin ubicación documentada'
    if ((espacio and espacio.pk == obra.espacio_id)
            or origen.strip().casefold() == destino.strip().casefold()):
        raise ValidationError('La ubicación de destino debe ser distinta de la de origen.')
    movimiento = Movimiento(
        obra=obra, tipo=datos['tipo'], fecha=fecha, origen=origen, destino=destino,
        espacio_origen=obra.espacio, espacio_destino=espacio,
        comentarios=datos['comentarios'], registrado_por=usuario,
    )
    movimiento.full_clean()
    # Compare-and-swap also protects SQLite, where select_for_update is a no-op.
    cambiadas = Obra.objects.filter(pk=obra.pk, actualizado_en=obra.actualizado_en).update(
        espacio=espacio, ubicacion=obra.ubicacion if espacio else destino,
        actualizado_en=timezone.now(),
    )
    if cambiadas != 1:
        raise ValidationError('La obra ha cambiado. Recarga la página.')
    movimiento.save()
    return movimiento


class MovimientoCreateView(InventarioAccessMixin, FormView):
    permission_required = (
        'gebichart.view_obra', 'gebichart.view_movimiento',
        'gebichart.add_movimiento', 'gebichart.change_obra',
    )
    form_class = MovimientoForm
    template_name = 'gebichart/movimiento_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        self.obra = get_object_or_404(
            Obra.objects.select_related('espacio__planta__edificio'), pk=self.kwargs['obra_pk'],
        )
        return {**kwargs, 'obra': self.obra}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['obra'] = self.obra
        return context

    def form_valid(self, form):
        try:
            registrar_movimiento(
                obra_pk=self.obra.pk, usuario=self.request.user, datos=form.cleaned_data,
            )
        except ValidationError as exc:
            for mensaje in exc.messages:
                form.add_error(None, mensaje)
            return self.form_invalid(form)
        messages.success(self.request, 'Movimiento registrado. La ubicación actual se ha actualizado.')
        return redirect(self.obra.get_absolute_url() + '#movimientos')


class MovimientoListView(InventarioAccessMixin, ListView):
    permission_required = ('gebichart.view_obra', 'gebichart.view_movimiento')
    model = Movimiento
    context_object_name = 'movimientos'
    template_name = 'gebichart/movimiento_list.html'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset().select_related('obra', 'registrado_por')
        obra = self.request.GET.get('obra', '')
        if obra:
            queryset = queryset.filter(obra_id=obra) if obra.isdecimal() else queryset.none()
        tipo = self.request.GET.get('tipo', '')
        if tipo:
            queryset = queryset.filter(tipo=tipo)
        query = self.request.GET.get('q', '').strip()
        if query:
            queryset = queryset.filter(
                Q(obra__codigo__icontains=query) | Q(obra__titulo__icontains=query)
                | Q(origen__icontains=query) | Q(destino__icontains=query)
                | Q(comentarios__icontains=query)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET.copy()
        params.pop('page', None)
        context.update(
            q=self.request.GET.get('q', '').strip(), tipo=self.request.GET.get('tipo', ''),
            obra_filtro=self.request.GET.get('obra', ''), tipos=Movimiento.Tipo.choices,
            filtros=params.urlencode(),
        )
        return context
