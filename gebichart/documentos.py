"""Adjuntos privados de movimientos, validados antes de escribir en almacenamiento."""
from contextlib import contextmanager
from email import policy
from email.parser import BytesParser
from pathlib import Path

from django import forms
from django.db import transaction
from PIL import Image, UnidentifiedImageError

from .forms import MultipleImageInput
from .models import DocumentoMovimiento


class DocumentosField(forms.FileField):
    widget = MultipleImageInput

    def clean(self, data, initial=None):
        archivos = list(data) if isinstance(data, (list, tuple)) else ([data] if data else [])
        if len(archivos) > 10 or sum(a.size for a in archivos) > 50 * 1024 * 1024:
            raise forms.ValidationError('Máximo 10 archivos y 50 MB por envío.')
        for archivo in archivos:
            super().clean(archivo)
            if archivo.size > 20 * 1024 * 1024:
                raise forms.ValidationError('Cada documento puede ocupar como máximo 20 MB.')
            extension = Path(archivo.name).suffix.lower()
            cabecera = archivo.read(1024)
            archivo.seek(0)
            valido = False
            if extension == '.pdf':
                valido = cabecera.startswith(b'%PDF-')
            elif extension == '.msg':
                valido = cabecera.startswith(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1')
            elif extension == '.eml':
                mensaje = BytesParser(policy=policy.default).parsebytes(archivo.read(), headersonly=True)
                valido = bool(mensaje.get('From') and (mensaje.get('To') or mensaje.get('Subject')))
            elif extension in {'.jpg', '.jpeg', '.png', '.webp'}:
                try:
                    with Image.open(archivo) as imagen:
                        valido = imagen.format == {
                            '.jpg': 'JPEG', '.jpeg': 'JPEG', '.png': 'PNG', '.webp': 'WEBP',
                        }[extension] and imagen.width * imagen.height <= 40_000_000
                        imagen.verify()
                except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
                    valido = False
            archivo.seek(0)
            if not valido:
                raise forms.ValidationError(
                    'Archivo no admitido o contenido incompatible. Usa PDF, EML, MSG, JPG, PNG o WebP.'
                )
        return archivos


@contextmanager
def documentos_transaction():
    nuevos = []
    try:
        with transaction.atomic():
            yield nuevos
    except Exception:
        for documento in nuevos:
            if documento.archivo and documento.archivo._committed:
                documento.archivo.delete(save=False)
        raise


def guardar_documentos(movimiento, archivos, usuario, nuevos):
    for archivo in archivos:
        documento = DocumentoMovimiento(
            movimiento=movimiento, archivo=archivo,
            nombre=Path(archivo.name.replace('\\', '/')).name[:255], subido_por=usuario,
        )
        nuevos.append(documento)
        documento.save()
