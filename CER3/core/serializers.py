from rest_framework import serializers
from .models import Actividad, Categoria


class CategoriaSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="id_categoria", read_only=True)

    class Meta:
        model = Categoria
        fields = ["id", "nombre", "descripcion"]


class ActividadPublicaSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="id_actividad", read_only=True)
    categorias = CategoriaSerializer(many=True, read_only=True)

    class Meta:
        model = Actividad
        fields = [
            "id",
            "nombre",
            "descripcion",
            "ubicacion",
            "latitud",
            "longitud",
            "fechaActividad",
            "duracion",
            "precioPersona",
            "capacidad",
            "categorias",
        ]