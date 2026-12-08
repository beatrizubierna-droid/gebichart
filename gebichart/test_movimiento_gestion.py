from datetime import timedelta
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from . import test_movimientos
from .models import CambioMovimiento, DocumentoMovimiento, Movimiento, Obra


class MovimientoGestionTests(TestCase):
    setUpTestData = classmethod(test_movimientos.MovimientoTests.setUpTestData.__func__)
    datos = test_movimientos.MovimientoTests.datos

    def setUp(self):
        self.media = self.enterContext(TemporaryDirectory())
        self.enterContext(override_settings(MEDIA_ROOT=self.media))
        self.client.force_login(self.editor)

    def crear(self, **datos):
        response = self.client.post(self.url, self.datos(**datos))
        self.assertEqual(response.status_code, 302)
        return Movimiento.objects.order_by('-pk').first()

    def datos_edicion(self, movimiento, **cambios):
        form = self.client.get(reverse('movimiento_update', args=[movimiento.pk])).context['form']
        datos = {nombre: form[nombre].value() or '' for nombre in form.fields
                 if nombre != 'documentos'}
        return {**datos, **cambios}

    def editar(self, movimiento, **cambios):
        return self.client.post(reverse('movimiento_update', args=[movimiento.pk]),
                                self.datos_edicion(movimiento, **cambios))

    def pdf(self, nombre='Solicitud.pdf'):
        return SimpleUploadedFile(nombre, b'%PDF-1.4\nDocumento de prueba\n%%EOF',
                                  content_type='application/pdf')

    def test_create_with_review_and_multiple_private_documents(self):
        foto = BytesIO()
        Image.new('RGB', (4, 4), 'white').save(foto, 'PNG')
        archivos = [self.pdf(), SimpleUploadedFile('Peticion.eml',
                    b'From: prueba@example.org\nTo: archivo@example.org\nSubject: Solicitud\n\nTexto'),
                    SimpleUploadedFile('Foto.png', foto.getvalue())]
        movimiento = self.crear(fecha_revision=timezone.localdate(), documentos=archivos)
        self.assertEqual(movimiento.fecha_revision, timezone.localdate())
        self.assertEqual(movimiento.documentos.count(), 3)
        self.assertIsNone(movimiento.revisado_en)
        self.assertTrue(all(d.archivo.storage.exists(d.archivo.name)
                            for d in movimiento.documentos.all()))
        response = self.client.get(movimiento.get_absolute_url())
        for archivo in archivos:
            self.assertContains(response, archivo.name)
        documento = movimiento.documentos.first()
        self.client.force_login(self.lector)
        response = self.client.get(documento.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertIn('attachment;', response['Content-Disposition'])
        self.assertEqual(response['Content-Type'], 'application/octet-stream')
        self.assertEqual(response['X-Content-Type-Options'], 'nosniff')
        self.assertEqual(response['Cache-Control'], 'private, no-store')
        self.assertTrue(b''.join(response.streaming_content).startswith(b'%PDF'))

    def test_reject_invalid_oversized_and_too_many_uploads_without_writes(self):
        casos = [
            [SimpleUploadedFile('script.html', b'<script>alert(1)</script>')],
            [SimpleUploadedFile('falso.pdf', b'No es PDF')],
            [SimpleUploadedFile('falso.png', b'No es una imagen')],
            [SimpleUploadedFile('falso.eml', b'sin cabeceras')],
            [self.pdf(f'{i}.pdf') for i in range(11)],
            [SimpleUploadedFile('grande.pdf', b'%PDF-' + b'x' * (20 * 1024 * 1024))],
        ]
        for archivos in casos:
            with self.subTest(nombre=archivos[0].name):
                response = self.client.post(self.url, self.datos(documentos=archivos))
                self.assertEqual(response.status_code, 200)
                self.assertIn('documentos', response.context['form'].errors)
                self.assertFalse(Movimiento.objects.exists())
                self.assertFalse(DocumentoMovimiento.objects.exists())
                self.obra.refresh_from_db()
                self.assertEqual(self.obra.espacio_id, self.sala.pk)
                self.assertEqual(list(Path(self.media).rglob('*.*')), [])

    def test_edit_all_fields_keeps_creator_and_audit_and_updates_last_destination(self):
        movimiento = self.crear()
        anterior = movimiento.creado_en
        fecha = timezone.localdate() - timedelta(days=2)
        response = self.editar(
            movimiento, tipo='restauracion', fecha=fecha.isoformat(),
            origen='Origen corregido', espacio_destino='', destino_libre='Taller de restauración',
            comentarios='Atendiendo la solicitud de conservación',
            fecha_revision=(timezone.localdate() + timedelta(days=30)).isoformat(),
            documentos=[self.pdf()],
        )
        self.assertRedirects(response, movimiento.get_absolute_url())
        movimiento.refresh_from_db()
        self.obra.refresh_from_db()
        self.assertEqual(movimiento.tipo, 'restauracion')
        self.assertEqual(movimiento.origen, 'Origen corregido')
        self.assertIsNone(movimiento.espacio_origen_id)
        self.assertEqual(movimiento.fecha, fecha)
        self.assertEqual(self.obra.ubicacion_actual, 'Taller de restauración')
        self.assertEqual(movimiento.registrado_por, self.editor)
        self.assertEqual(movimiento.creado_en, anterior)
        cambio = movimiento.cambios.get()
        self.assertEqual(cambio.anterior['tipo'], 'traslado')
        self.assertEqual(cambio.posterior['tipo'], 'restauracion')
        self.assertEqual(cambio.usuario, self.editor)
        self.assertContains(self.client.get(movimiento.get_absolute_url()), 'Origen corregido')

    def test_historical_edit_does_not_move_current_work_or_rewrite_next_origin(self):
        primero = self.crear()
        segundo = self.crear(espacio_destino=self.sala.pk)
        origen_segundo = segundo.origen
        self.assertEqual(self.editar(primero, espacio_destino='', destino_libre='Depósito corregido',
                                     comentarios='Corrección documental').status_code, 302)
        self.obra.refresh_from_db()
        segundo.refresh_from_db()
        self.assertEqual(self.obra.espacio_id, self.sala.pk)
        self.assertEqual(segundo.origen, origen_segundo)

    def test_corrected_current_location_is_not_overwritten_by_edit(self):
        movimiento = self.crear()
        self.obra.refresh_from_db()
        self.obra.espacio = self.sala
        self.obra.save()
        self.assertContains(self.editar(movimiento, espacio_destino='', destino_libre='Taller'),
                            'se corrigió fuera de este movimiento')
        self.obra.refresh_from_db()
        self.assertEqual(self.obra.espacio_id, self.sala.pk)
        self.assertEqual(self.editar(movimiento, comentarios='Solo comentario').status_code, 302)

    def test_edit_does_not_refresh_historical_labels_after_catalog_rename(self):
        movimiento = self.crear()
        destino = movimiento.destino
        self.almacen.nombre = 'Nuevo nombre del almacén'
        self.almacen.save()
        self.editar(movimiento, comentarios='Documento complementario')
        movimiento.refresh_from_db()
        self.assertEqual(movimiento.destino, destino)

    def test_review_alerts_only_overdue_pending_visible_with_permissions(self):
        hoy = timezone.localdate()
        vencido = self.crear(fecha=(hoy - timedelta(days=3)).isoformat(),
                            fecha_revision=(hoy - timedelta(days=1)).isoformat())
        self.crear(espacio_destino=self.sala.pk, fecha_revision=hoy.isoformat())
        self.crear(espacio_destino='', destino_libre='Taller',
                   fecha_revision=(hoy + timedelta(days=1)).isoformat())
        response = self.client.get(reverse('home'))
        self.assertEqual(response.context['total_avisos'], 1)
        self.assertEqual(list(response.context['avisos_revision']), [vencido])
        self.assertContains(response, vencido.get_absolute_url())
        response = self.client.get(self.listado, {'revision': 'vencida'})
        self.assertEqual(list(response.context['movimientos']), [vencido])
        self.assertContains(response, 'name="revision" value="vencida"')
        self.client.force_login(self.lector)
        self.assertEqual(self.client.get(reverse('home')).context['total_avisos'], 1)
        self.client.force_login(self.sin_acceso)
        self.assertNotContains(self.client.get(reverse('home')), 'Avisos de revisión')

    def test_mark_review_completed_dismisses_alert_without_moving_work(self):
        hoy = timezone.localdate()
        movimiento = self.crear(fecha=(hoy - timedelta(days=3)).isoformat(),
                                fecha_revision=(hoy - timedelta(days=1)).isoformat())
        version = self.client.get(movimiento.get_absolute_url()).context['version']
        url = reverse('movimiento_revisar', args=[movimiento.pk])
        self.assertRedirects(self.client.post(url, {'estado': version}), movimiento.get_absolute_url())
        movimiento.refresh_from_db()
        self.assertIsNotNone(movimiento.revisado_en)
        self.assertEqual(movimiento.revisado_por, self.editor)
        self.obra.refresh_from_db()
        self.assertEqual(self.obra.espacio_id, self.almacen.pk)
        self.assertEqual(self.client.get(reverse('home')).context['total_avisos'], 0)
        self.assertEqual(movimiento.cambios.count(), 1)
        self.client.post(url, {'estado': version})
        self.assertEqual(movimiento.cambios.count(), 1)
        # Una nueva fecha de revisión vuelve a abrir el seguimiento.
        self.editar(movimiento, fecha_revision=hoy.isoformat())
        movimiento.refresh_from_db()
        self.assertIsNone(movimiento.revisado_en)
        self.assertIsNone(movimiento.revisado_por_id)

    def test_clearing_review_date_and_reopening_review(self):
        hoy = timezone.localdate()
        movimiento = self.crear(fecha_revision=hoy.isoformat())
        self.editar(movimiento, revision_realizada='on')
        movimiento.refresh_from_db()
        self.assertIsNotNone(movimiento.revisado_en)
        self.editar(movimiento, revision_realizada='')
        movimiento.refresh_from_db()
        self.assertIsNone(movimiento.revisado_en)
        self.assertEqual(self.editar(movimiento, fecha_revision='', revision_realizada='').status_code, 302)
        movimiento.refresh_from_db()
        self.assertIsNone(movimiento.fecha_revision)
        self.assertEqual(self.editar(movimiento, revision_realizada='on').status_code, 200)

    def test_review_date_cannot_precede_movement(self):
        response = self.client.post(self.url, self.datos(
            fecha_revision=(timezone.localdate() - timedelta(days=1)).isoformat(),
        ))
        self.assertEqual(response.status_code, 200)
        self.assertIn('fecha_revision', response.context['form'].errors)
        self.assertFalse(Movimiento.objects.exists())

    def test_edit_obsolete_form_is_rejected_and_files_are_preserved(self):
        movimiento = self.crear(documentos=[self.pdf()])
        datos = self.datos_edicion(movimiento, comentarios='Primer cambio')
        url = reverse('movimiento_update', args=[movimiento.pk])
        self.assertEqual(self.client.post(url, datos).status_code, 302)
        self.assertContains(self.client.post(url, {**datos, 'comentarios': 'Cambio obsoleto'}),
                            'El movimiento ha cambiado')
        movimiento.refresh_from_db()
        self.assertEqual(movimiento.comentarios, 'Primer cambio')
        self.assertEqual(movimiento.documentos.count(), 1)
        self.assertTrue(movimiento.documentos.get().archivo.storage.exists(
            movimiento.documentos.get().archivo.name))
        self.assertEqual(movimiento.cambios.count(), 1)

    def test_failed_attachment_rolls_back_creation_and_cleans_files(self):
        original = DocumentoMovimiento.save
        def falla_despues_de_guardar(documento, *args, **kwargs):
            original(documento, *args, **kwargs)
            raise RuntimeError('Fallo simulado')
        with (patch.object(DocumentoMovimiento, 'save', falla_despues_de_guardar),
              self.assertRaises(RuntimeError)):
            self.client.post(self.url, self.datos(documentos=[self.pdf()]))
        self.assertFalse(Movimiento.objects.exists())
        self.assertFalse(DocumentoMovimiento.objects.exists())
        self.obra.refresh_from_db()
        self.assertEqual(self.obra.espacio_id, self.sala.pk)
        self.assertFalse(any(p.is_file() for p in Path(self.media).rglob('*')))

    def test_failed_attachment_rolls_back_edits_and_audit(self):
        movimiento = self.crear()
        original = DocumentoMovimiento.save
        def falla_despues_de_guardar(documento, *args, **kwargs):
            original(documento, *args, **kwargs)
            raise RuntimeError('Fallo simulado')
        datos = self.datos_edicion(movimiento, comentarios='No debe guardarse',
                                   espacio_destino='', destino_libre='Taller',
                                   documentos=[self.pdf()])
        with (patch.object(DocumentoMovimiento, 'save', falla_despues_de_guardar),
              self.assertRaises(RuntimeError)):
            self.client.post(reverse('movimiento_update', args=[movimiento.pk]), datos)
        movimiento.refresh_from_db()
        self.obra.refresh_from_db()
        self.assertEqual(movimiento.comentarios, 'Por orden de Alcaldía')
        self.assertEqual(self.obra.espacio_id, self.almacen.pk)
        self.assertFalse(CambioMovimiento.objects.exists())
        self.assertFalse(any(p.is_file() for p in Path(self.media).rglob('*')))

    def test_detail_edit_review_and_download_permissions_and_csrf(self):
        movimiento = self.crear(documentos=[self.pdf()])
        lectura = [movimiento.get_absolute_url(), movimiento.documentos.get().get_absolute_url()]
        escritura = [reverse('movimiento_update', args=[movimiento.pk]),
                     reverse('movimiento_revisar', args=[movimiento.pk])]
        self.client.logout()
        for url in lectura + escritura:
            self.assertEqual(self.client.get(url).status_code, 302)
        for usuario in (self.lector, self.sin_acceso):
            self.client.force_login(usuario)
            for url in escritura:
                self.assertEqual(self.client.post(url, {}).status_code, 403)
            if usuario == self.sin_acceso:
                for url in lectura:
                    self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(self.editor)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.editor)
        for url in escritura:
            self.assertEqual(client.post(url, {}).status_code, 403)
        self.assertEqual(self.client.get(escritura[1]).status_code, 405)
        doc = movimiento.documentos.get()
        self.assertEqual(self.client.get(reverse('movimiento_documento',
                         args=[movimiento.pk + 999, doc.pk])).status_code, 404)
        doc.archivo.delete(save=False)
        self.assertEqual(self.client.get(doc.get_absolute_url()).status_code, 404)

    def test_custom_permissions_need_both_work_and_movement_edit(self):
        movimiento = self.crear()
        self.sin_acceso.user_permissions.add(*Permission.objects.filter(codename__in=[
            'view_obra', 'view_movimiento', 'change_movimiento',
        ]))
        self.client.force_login(self.sin_acceso)
        self.assertEqual(self.client.get(reverse('movimiento_update', args=[movimiento.pk])).status_code, 403)
        call_command('crear_roles', stdout=StringIO())
        self.assertFalse(self.sin_acceso.groups.exists())

    def test_dates_cannot_reorder_history(self):
        hoy = timezone.localdate()
        primero = self.crear(fecha=(hoy - timedelta(days=2)).isoformat())
        segundo = self.crear(espacio_destino=self.sala.pk, fecha=hoy.isoformat())
        self.assertContains(self.editar(segundo, fecha=(hoy - timedelta(days=3)).isoformat()),
                            'respetar el orden del historial')
        self.assertContains(self.editar(primero, fecha=(hoy + timedelta(days=1)).isoformat()),
                            'respetar el orden del historial')
        self.assertEqual(Obra.objects.count(), 1)
