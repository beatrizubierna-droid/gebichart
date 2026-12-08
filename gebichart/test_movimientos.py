from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.db.models.deletion import ProtectedError
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Edificio, Movimiento, Obra, Planta, Ubicacion


class MovimientoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('crear_roles', stdout=StringIO())
        cls.editor = get_user_model().objects.create_user('gestor')
        cls.lector = get_user_model().objects.create_user('lector')
        cls.sin_acceso = get_user_model().objects.create_user('staff', is_staff=True)
        cls.editor.groups.add(Group.objects.get(name='Gestión inventario'))
        cls.lector.groups.add(Group.objects.get(name='Consulta inventario'))
        edificio = Edificio.objects.create(codigo='AYTO', nombre='Ayuntamiento')
        planta = Planta.objects.create(edificio=edificio, nombre='Baja')
        cls.sala = Ubicacion.objects.create(planta=planta, nombre='Sala de plenos')
        cls.almacen = Ubicacion.objects.create(planta=planta, nombre='Almacén')
        cls.obra = Obra.objects.create(
            codigo='MOV-01', titulo='Obra de prueba', tipo='pintura',
            espacio=cls.sala, ubicacion='Referencia anterior',
        )
        cls.url = reverse('movimiento_create', args=[cls.obra.pk])
        cls.listado = reverse('movimiento_list')

    def setUp(self):
        self.client.force_login(self.editor)

    def datos(self, **cambios):
        form = self.client.get(self.url).context['form']
        return {
            'tipo': 'traslado', 'fecha': timezone.localdate().isoformat(),
            'espacio_destino': self.almacen.pk, 'destino_libre': '',
            'comentarios': 'Por orden de Alcaldía', 'estado': form['estado'].value(),
            **cambios,
        }

    def test_catalog_move_updates_location_and_preserves_history_and_other_data(self):
        origen = str(self.sala)
        response = self.client.post(self.url, self.datos())
        self.assertRedirects(response, self.obra.get_absolute_url() + '#movimientos')
        self.obra.refresh_from_db()
        movimiento = Movimiento.objects.get()
        self.assertEqual(self.obra.espacio_id, self.almacen.pk)
        self.assertEqual(self.obra.ubicacion, 'Referencia anterior')
        self.assertEqual(self.obra.titulo, 'Obra de prueba')
        self.assertEqual(movimiento.origen, origen)
        self.assertEqual(movimiento.destino, str(self.almacen))
        self.assertEqual(movimiento.espacio_origen, self.sala)
        self.assertEqual(movimiento.registrado_por, self.editor)
        self.sala.nombre = 'Sala renombrada'
        self.sala.save()
        movimiento.refresh_from_db()
        self.assertEqual(movimiento.origen, origen)
        self.assertContains(self.client.get(self.obra.get_absolute_url()), origen)

    def test_all_types_and_external_locations_and_return(self):
        for tipo in Movimiento.Tipo.values:
            with self.subTest(tipo=tipo):
                self.assertEqual(self.client.post(self.url, self.datos(
                    tipo=tipo, espacio_destino='', destino_libre=f'Taller {tipo}',
                )).status_code, 302)
                self.obra.refresh_from_db()
                self.assertIsNone(self.obra.espacio_id)
                self.assertEqual(self.obra.ubicacion_actual, f'Taller {tipo}')
        response = self.client.post(self.url, self.datos(
            tipo='devolucion', espacio_destino=self.sala.pk,
        ))
        self.assertEqual(response.status_code, 302)
        self.obra.refresh_from_db()
        self.assertEqual(self.obra.espacio_id, self.sala.pk)
        self.assertEqual(Movimiento.objects.first().origen, 'Taller almacenamiento')

    def test_unknown_initial_location_is_explicit(self):
        self.obra.espacio = None
        self.obra.ubicacion = ''
        self.obra.save()
        self.client.post(self.url, self.datos())
        self.assertEqual(Movimiento.objects.get().origen, 'Sin ubicación documentada')

    def test_permissions_for_anonymous_reader_staff_and_editor(self):
        self.client.logout()
        for url in (self.url, self.listado):
            self.assertEqual(self.client.get(url).status_code, 302)
            self.assertEqual(self.client.post(url, {}).status_code, 302)
        self.client.force_login(self.sin_acceso)
        for url in (self.url, self.listado):
            self.assertEqual(self.client.get(url).status_code, 403)
            self.assertEqual(self.client.post(url, {}).status_code, 403)
        self.client.force_login(self.lector)
        self.assertEqual(self.client.get(self.listado).status_code, 200)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(self.url, {}).status_code, 403)
        self.assertNotContains(self.client.get(self.obra.get_absolute_url()), 'Registrar movimiento')
        self.assertEqual(Movimiento.objects.count(), 0)

    def test_inventory_read_alone_does_not_disclose_movements(self):
        self.client.post(self.url, self.datos(comentarios='Información del historial'))
        self.sin_acceso.user_permissions.add(Permission.objects.get(codename='view_obra'))
        self.client.force_login(self.sin_acceso)
        self.assertNotContains(self.client.get(self.obra.get_absolute_url()), 'Información del historial')
        self.assertEqual(self.client.get(self.listado).status_code, 403)

    def test_destination_validation_and_required_fields_do_not_write(self):
        cases = [
            {'espacio_destino': '', 'destino_libre': ''},
            {'destino_libre': 'Taller'},
            {'espacio_destino': 999999},
            {'espacio_destino': self.sala.pk},
            {'tipo': 'invalido'}, {'fecha': ''},
            {'fecha': (timezone.localdate() + timedelta(days=1)).isoformat()},
        ]
        for changes in cases:
            with self.subTest(changes=changes):
                self.assertEqual(self.client.post(self.url, self.datos(**changes)).status_code, 200)
                self.assertEqual(Movimiento.objects.count(), 0)
                self.obra.refresh_from_db()
                self.assertEqual(self.obra.espacio_id, self.sala.pk)

    def test_stale_form_and_duplicate_submission_are_rejected(self):
        datos = self.datos()
        self.assertEqual(self.client.post(self.url, datos).status_code, 302)
        self.assertContains(self.client.post(self.url, datos), 'La obra ha cambiado')
        self.assertEqual(Movimiento.objects.count(), 1)
        datos = self.datos(espacio_destino=self.sala.pk)
        self.obra.refresh_from_db()
        self.obra.titulo = 'Edición concurrente'
        self.obra.save()
        self.assertContains(self.client.post(self.url, datos), 'La obra ha cambiado')
        self.assertEqual(Movimiento.objects.count(), 1)

    def test_tampered_origin_and_state_cannot_change_history(self):
        datos = self.datos(estado='firma-invalida', origen='Origen inventado')
        self.assertContains(self.client.post(self.url, datos), 'El formulario ha caducado')
        self.assertEqual(Movimiento.objects.count(), 0)
        datos = self.datos(origen='Origen inventado', obra=999999)
        self.client.post(self.url, datos)
        self.assertEqual(Movimiento.objects.get().origen, str(self.sala))
        self.assertEqual(Movimiento.objects.get().obra_id, self.obra.pk)

    def test_dates_are_chronological_and_same_day_moves_are_ordered(self):
        ayer = timezone.localdate() - timedelta(days=1)
        self.client.post(self.url, self.datos(fecha=ayer.isoformat()))
        respuesta = self.client.post(self.url, self.datos(
            fecha=(ayer - timedelta(days=1)).isoformat(), espacio_destino=self.sala.pk,
        ))
        self.assertContains(respuesta, 'anterior al último movimiento')
        self.client.post(self.url, self.datos(fecha=ayer.isoformat(), espacio_destino=self.sala.pk))
        self.assertEqual(Movimiento.objects.count(), 2)
        self.assertEqual(Movimiento.objects.first().espacio_destino, self.sala)

    def test_movement_and_location_rollback_together_on_save_failure(self):
        datos = self.datos()
        with (
            patch.object(Movimiento, 'save', side_effect=RuntimeError('Fallo simulado')),
            self.assertRaises(RuntimeError),
        ):
            self.client.post(self.url, datos)
        self.obra.refresh_from_db()
        self.assertEqual(self.obra.espacio_id, self.sala.pk)
        self.assertEqual(Movimiento.objects.count(), 0)

    def test_list_filters_escaping_pagination_and_history(self):
        for i in range(22):
            self.client.post(self.url, self.datos(
                espacio_destino='', destino_libre=f'Taller {i}',
                comentarios='<script>alert(1)</script>',
            ))
        response = self.client.get(self.listado, {'q': 'Taller', 'tipo': 'traslado', 'page': 2})
        self.assertEqual(len(response.context['movimientos']), 2)
        self.assertContains(response, '&lt;script&gt;')
        self.assertNotContains(response, '<script>alert(1)</script>')
        self.assertContains(response, 'q=Taller&amp;tipo=traslado')
        self.assertEqual(self.client.get(self.listado, {'tipo': 'cesion'}).context['paginator'].count, 0)
        self.assertEqual(self.client.get(self.listado, {'obra': 'bad'}).context['paginator'].count, 0)
        self.assertEqual(self.client.get(self.listado, {'obra': self.obra.pk}).context['paginator'].count, 22)
        response = self.client.get(self.obra.get_absolute_url())
        self.assertContains(response, 'Consultar todo el historial')
        self.assertContains(response, 'Taller 21')
        self.assertNotContains(response, '<td>Taller 0</td>')

    def test_csrf_required_and_unknown_work_is_404(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.editor)
        self.assertEqual(client.post(self.url, {}).status_code, 403)
        self.assertEqual(self.client.get(reverse('movimiento_create', args=[999999])).status_code, 404)

    def test_admin_is_read_only_and_historical_relations_are_protected(self):
        self.client.post(self.url, self.datos())
        admin = get_user_model().objects.create_superuser('admin-movimientos')
        self.client.force_login(admin)
        movimiento = Movimiento.objects.get()
        self.assertEqual(self.client.get(reverse('admin:gebichart_movimiento_changelist')).status_code, 200)
        detail = reverse('admin:gebichart_movimiento_change', args=[movimiento.pk])
        self.assertEqual(self.client.get(detail).status_code, 200)
        self.assertEqual(self.client.post(detail, {'comentarios': 'Alterado'}).status_code, 403)
        self.assertEqual(self.client.get(reverse('admin:gebichart_movimiento_add')).status_code, 403)
        for obj in (self.obra, self.sala):
            with self.assertRaises(ProtectedError):
                obj.delete()

    def test_role_refresh_preserves_membership_and_limits_movement_permissions(self):
        call_command('crear_roles', stdout=StringIO())
        self.assertTrue(self.lector.has_perm('gebichart.view_movimiento'))
        self.assertFalse(self.lector.has_perm('gebichart.add_movimiento'))
        self.assertTrue(self.editor.has_perm('gebichart.add_movimiento'))
        self.assertFalse(self.editor.has_perm('gebichart.change_movimiento'))
        self.assertFalse(self.editor.has_perm('gebichart.delete_movimiento'))
