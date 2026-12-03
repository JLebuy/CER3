#from django.test import TestCase

from datetime import timedelta
from unittest.mock import patch
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from .models import Actividad, Categoria
from .services import obtener_clima_actividad


class ApiYClimaTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.cat_trekking = Categoria.objects.create(nombre="Trekking")
        self.cat_cultura = Categoria.objects.create(nombre="Cultura")

        self.act_publicada = Actividad.objects.create(
            nombre="Cerro Santa Lucía",
            descripcion="Tour guiado",
            ubicacion="Santiago",
            latitud=-33.440000,
            longitud=-70.643000,
            duracion=2,
            precioPersona=10000,
            capacidad=15,
            estadoPublicacion="publicada",
        )
        self.act_publicada.categorias.add(self.cat_trekking)

        self.act_borrador = Actividad.objects.create(
            nombre="Actividad Oculta",
            descripcion="No publicada",
            ubicacion="Valparaíso",
            latitud=-33.047200,
            longitud=-71.612700,
            duracion=3,
            precioPersona=15000,
            capacidad=10,
            estadoPublicacion="borrador",
        )
        self.act_borrador.categorias.add(self.cat_cultura)

    def test_listar_solo_publicadas(self):
        resp = self.client.get("/api/actividades/")
        self.assertEqual(resp.status_code, 200)
        nombres = [item["nombre"] for item in resp.data]
        self.assertIn("Cerro Santa Lucía", nombres)
        self.assertNotIn("Actividad Oculta", nombres)

    def test_filtrar_por_categoria(self):
        resp = self.client.get(f"/api/actividades/?categoria={self.cat_trekking.id_categoria}")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]["nombre"], "Cerro Santa Lucía")

    def test_detalle_publicada_y_404_en_oculta(self):
        resp_ok = self.client.get(f"/api/actividades/{self.act_publicada.id_actividad}/")
        self.assertEqual(resp_ok.status_code, 200)

        resp_404 = self.client.get(f"/api/actividades/{self.act_borrador.id_actividad}/")
        self.assertEqual(resp_404.status_code, 404)

    def test_metodos_no_permitidos_retornan_405(self):
        url = f"/api/actividades/{self.act_publicada.id_actividad}/"
        for metodo in [self.client.post, self.client.put, self.client.patch, self.client.delete, self.client.head, self.client.options]:
            resp = metodo(url)
            self.assertEqual(resp.status_code, 405)

    def test_clima_fuera_de_14_dias_retorna_none(self):
        # auto_now_add=True fija fechaActividad al momento de crear; forzamos fecha futura (+25 días)
        fecha_lejana = timezone.now() + timedelta(days=25)
        Actividad.objects.filter(pk=self.act_publicada.pk).update(fechaActividad=fecha_lejana)
        self.act_publicada.refresh_from_db()

        self.assertIsNone(obtener_clima_actividad(self.act_publicada))

    @patch("core.services.requests.get")
    def test_clima_dentro_de_14_dias_retorna_datos(self, mock_get):
        fecha_cercana = timezone.now() + timedelta(days=3)
        fecha_str = fecha_cercana.date().isoformat()
        Actividad.objects.filter(pk=self.act_publicada.pk).update(fechaActividad=fecha_cercana)
        self.act_publicada.refresh_from_db()

        mock_get.return_value.status_code = 200
        mock_get.return_value.raise_for_status.return_value = None
        mock_get.return_value.json.return_value = {
            "daily": {
                "time": [fecha_str],
                "temperature_2m_min": [12.0],
                "temperature_2m_max": [24.0],
                "weather_code": [0],
            }
        }

        clima = obtener_clima_actividad(self.act_publicada)
        self.assertIsNotNone(clima)
        self.assertEqual(clima["condicion"], "Despejado")
