"""Registro de movimientos y actualización indivisible de la ubicación actual."""
from django import forms
from django.contrib import messages
from django.core import signing
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views import View
from django.views.generic import DetailView, FormView, ListView

from .documentos import DocumentosField, documentos_transaction, guardar_documentos
from .models import CambioMovimiento, DocumentoMovimiento, Movimiento, Obra, Ubicacion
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
    fecha_revision = forms.DateField(
        label='Fecha de revisión (opcional)', required=False,
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        help_text='Por ejemplo, vencimiento del préstamo o fecha prevista de restauración.',
    )
    documentos = DocumentosField(
        label='Adjuntar documentos', required=False,
        help_text='PDF, correos EML/MSG o fotos JPG/PNG/WebP. Hasta 10 archivos, '
                  '20 MB por archivo y 50 MB por envío. Los adjuntos existentes se conservan.',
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
        if (datos.get('fecha_revision') and datos.get('fecha')
                and datos['fecha_revision'] < datos['fecha']):
            self.add_error('fecha_revision', 'La revisión no puede ser anterior al movimiento.')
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
        fecha_revision=datos.get('fecha_revision'),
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
            with documentos_transaction() as nuevos:
                movimiento = registrar_movimiento(
                    obra_pk=self.obra.pk, usuario=self.request.user, datos=form.cleaned_data,
                )
                guardar_documentos(movimiento, form.cleaned_data['documentos'],
                                   self.request.user, nuevos)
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
        if self.request.GET.get('revision') == 'vencida':
            queryset = queryset.filter(fecha_revision__lt=timezone.localdate(), revisado_en__isnull=True)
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
            revision=self.request.GET.get('revision', ''),
            filtros=params.urlencode(),
        )
        return context


def version_movimiento(movimiento):
    return [movimiento.pk, movimiento.actualizado_en.isoformat()]


def datos_historial(movimiento):
    campos = ('tipo', 'fecha', 'origen', 'destino', 'espacio_origen_id',
              'espacio_destino_id', 'comentarios', 'fecha_revision',
              'revisado_en', 'revisado_por_id')
    return {campo: (valor.isoformat() if hasattr(valor, 'isoformat') else valor)
            for campo in campos for valor in [getattr(movimiento, campo)]}


class MovimientoEditForm(MovimientoForm):
    origen = forms.CharField(label='Ubicación de origen', max_length=500)
    revision_realizada = forms.BooleanField(label='Revisión realizada', required=False)

    def __init__(self, *args, movimiento, **kwargs):
        self.movimiento = movimiento
        super().__init__(*args, obra=movimiento.obra, **kwargs)
        self.initial.update({
            'tipo': movimiento.tipo, 'fecha': movimiento.fecha,
            'origen': movimiento.origen, 'espacio_destino': movimiento.espacio_destino_id,
            'destino_libre': '' if movimiento.espacio_destino_id else movimiento.destino,
            'comentarios': movimiento.comentarios, 'fecha_revision': movimiento.fecha_revision,
            'revision_realizada': bool(movimiento.revisado_en),
            'estado': signing.dumps(version_movimiento(movimiento), salt='editar-movimiento'),
        })
        self.fields['revision_realizada'].widget.attrs['class'] = ''
        self.fields['fecha_revision'].help_text += (
            ' Cambiar esta fecha vuelve a dejar la revisión pendiente.'
        )

    def clean_estado(self):
        try:
            version = signing.loads(self.cleaned_data['estado'], salt='editar-movimiento',
                                    max_age=86400)
        except signing.BadSignature as exc:
            raise ValidationError('El formulario ha caducado. Recarga la página.') from exc
        if version != version_movimiento(self.movimiento):
            raise ValidationError('El movimiento ha cambiado. Recarga la página.')
        return version

    def clean(self):
        datos = super().clean()
        if datos.get('revision_realizada') and not datos.get('fecha_revision'):
            self.add_error('revision_realizada', 'Indica una fecha de revisión o desmarca esta opción.')
        return datos


@transaction.atomic
def editar_movimiento(*, pk, usuario, datos):
    # Mismo orden de bloqueo que el registro: primero la obra, después el movimiento.
    obra_id = Movimiento.objects.values_list('obra_id', flat=True).get(pk=pk)
    obra = Obra.objects.select_for_update().get(pk=obra_id)
    movimiento = Movimiento.objects.select_for_update().get(pk=pk)
    if datos['estado'] != version_movimiento(movimiento):
        raise ValidationError('El movimiento ha cambiado. Recarga la página.')
    fecha = datos['fecha']
    anterior = obra.movimientos.filter(pk__lt=pk).order_by('-pk').first()
    siguiente = obra.movimientos.filter(pk__gt=pk).order_by('pk').first()
    if (fecha > timezone.localdate() or (anterior and fecha < anterior.fecha)
            or (siguiente and fecha > siguiente.fecha)):
        raise ValidationError('La fecha debe respetar el orden del historial y no ser futura.')
    antes = datos_historial(movimiento)
    espacio = datos['espacio_destino']
    mismo_espacio = espacio and espacio.pk == movimiento.espacio_destino_id
    destino = (movimiento.destino if mismo_espacio else str(espacio)) if espacio else datos['destino_libre']
    cambia_destino = (getattr(espacio, 'pk', None) != movimiento.espacio_destino_id
                      or destino != movimiento.destino)
    if ((espacio and espacio.pk == movimiento.espacio_origen_id
         and datos['origen'] == movimiento.origen)
            or datos['origen'].strip().casefold() == destino.strip().casefold()):
        raise ValidationError('El destino debe ser distinto del origen.')
    if cambia_destino and not siguiente:
        coincide = (obra.espacio_id == movimiento.espacio_destino_id
                    if movimiento.espacio_destino_id else
                    obra.espacio_id is None and obra.ubicacion == movimiento.destino)
        if not coincide:
            raise ValidationError('La ubicación actual se corrigió fuera de este movimiento. '
                                  'Registra un nuevo movimiento para cambiar el destino.')
        if Obra.objects.filter(pk=obra.pk, actualizado_en=obra.actualizado_en).update(
            espacio=espacio, ubicacion=obra.ubicacion if espacio else destino,
            actualizado_en=timezone.now(),
        ) != 1:
            raise ValidationError('La obra ha cambiado. Recarga la página.')
    if datos['origen'] != movimiento.origen:
        movimiento.espacio_origen = None
    movimiento.origen = datos['origen']
    movimiento.destino = destino
    movimiento.espacio_destino = espacio
    movimiento.tipo = datos['tipo']
    movimiento.fecha = fecha
    movimiento.comentarios = datos['comentarios']
    fecha_revision = datos.get('fecha_revision')
    if fecha_revision != movimiento.fecha_revision or not datos.get('revision_realizada'):
        movimiento.revisado_en = None
        movimiento.revisado_por = None
    elif not movimiento.revisado_en:
        movimiento.revisado_en = timezone.now()
        movimiento.revisado_por = usuario
    movimiento.fecha_revision = fecha_revision
    movimiento.full_clean()
    nueva_version = timezone.now()
    campos = {c: getattr(movimiento, c) for c in antes}
    campos['actualizado_en'] = nueva_version
    if Movimiento.objects.filter(pk=pk, actualizado_en=movimiento.actualizado_en).update(**campos) != 1:
        raise ValidationError('El movimiento ha cambiado. Recarga la página.')
    movimiento.actualizado_en = nueva_version
    CambioMovimiento.objects.create(movimiento=movimiento, anterior=antes,
                                     posterior=datos_historial(movimiento), usuario=usuario)
    return movimiento


class MovimientoDetailView(InventarioAccessMixin, DetailView):
    permission_required = ('gebichart.view_obra', 'gebichart.view_movimiento')
    model = Movimiento
    context_object_name = 'movimiento'
    template_name = 'gebichart/movimiento_detail.html'
    queryset = Movimiento.objects.select_related('obra', 'registrado_por', 'revisado_por')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['version'] = signing.dumps(version_movimiento(self.object), salt='editar-movimiento')
        cambios = list(self.object.cambios.select_related('usuario').all()[:20])
        campos = ('tipo', 'fecha', 'origen', 'destino', 'comentarios', 'fecha_revision', 'revisado_en')
        for cambio in cambios:
            cambio.diferencias = [
                (Movimiento._meta.get_field(c).verbose_name,
                 cambio.anterior.get(c), cambio.posterior.get(c))
                for c in campos if cambio.anterior.get(c) != cambio.posterior.get(c)
            ]
        context['cambios'] = cambios
        return context


class MovimientoUpdateView(InventarioAccessMixin, FormView):
    permission_required = ('gebichart.view_obra', 'gebichart.view_movimiento',
                           'gebichart.change_movimiento', 'gebichart.change_obra')
    form_class = MovimientoEditForm
    template_name = 'gebichart/movimiento_edit.html'

    def get_form_kwargs(self):
        self.movimiento = get_object_or_404(Movimiento.objects.select_related('obra'),
                                            pk=self.kwargs['pk'])
        return {**super().get_form_kwargs(), 'movimiento': self.movimiento}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['movimiento'] = self.movimiento
        return context

    def form_valid(self, form):
        try:
            with documentos_transaction() as nuevos:
                movimiento = editar_movimiento(pk=self.movimiento.pk, usuario=self.request.user,
                                                 datos=form.cleaned_data)
                guardar_documentos(movimiento, form.cleaned_data['documentos'],
                                   self.request.user, nuevos)
        except ValidationError as exc:
            for mensaje in exc.messages:
                form.add_error(None, mensaje)
            return self.form_invalid(form)
        messages.success(self.request, 'Movimiento actualizado y documentos guardados.')
        return redirect(movimiento)


class DocumentoMovimientoView(InventarioAccessMixin, View):
    permission_required = ('gebichart.view_obra', 'gebichart.view_movimiento')

    def get(self, request, movimiento_pk, pk):
        documento = get_object_or_404(DocumentoMovimiento, pk=pk, movimiento_id=movimiento_pk)
        try:
            archivo = documento.archivo.open('rb')
        except FileNotFoundError as exc:
            raise Http404('Documento no disponible.') from exc
        response = FileResponse(archivo, as_attachment=True, filename=documento.nombre,
                                content_type='application/octet-stream')
        response['Cache-Control'] = 'private, no-store'
        response['X-Content-Type-Options'] = 'nosniff'
        return response


class MovimientoRevisarView(InventarioAccessMixin, View):
    permission_required = MovimientoUpdateView.permission_required

    def post(self, request, pk):
        movimiento = get_object_or_404(Movimiento, pk=pk)
        try:
            estado = signing.loads(request.POST.get('estado', ''), salt='editar-movimiento',
                                   max_age=86400)
        except signing.BadSignature:
            messages.error(request, 'El formulario ha caducado. Recarga la página.')
            return redirect(movimiento)
        with transaction.atomic():
            movimiento = Movimiento.objects.select_for_update().get(pk=pk)
            if estado != version_movimiento(movimiento):
                messages.error(request, 'El movimiento ha cambiado. Recarga la página.')
            elif not movimiento.fecha_revision or movimiento.revisado_en:
                messages.info(request, 'Este movimiento no tiene una revisión pendiente.')
            else:
                antes = datos_historial(movimiento)
                ahora = timezone.now()
                if Movimiento.objects.filter(pk=pk, actualizado_en=movimiento.actualizado_en).update(
                    revisado_en=ahora, revisado_por=request.user, actualizado_en=ahora,
                ) == 1:
                    movimiento.refresh_from_db()
                    CambioMovimiento.objects.create(movimiento=movimiento, anterior=antes,
                                                     posterior=datos_historial(movimiento),
                                                     usuario=request.user)
                    messages.success(request, 'Revisión marcada como realizada.')
                else:
                    messages.error(request, 'El movimiento ha cambiado. Recarga la página.')
        return redirect(movimiento)
