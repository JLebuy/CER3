from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Actividad
from .serializers import ActividadPublicaSerializer


class SoloGetAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def head(self, request, *args, **kwargs):
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    def options(self, request, *args, **kwargs):
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    def post(self, request, *args, **kwargs):
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    def put(self, request, *args, **kwargs):
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    def patch(self, request, *args, **kwargs):
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    def delete(self, request, *args, **kwargs):
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)


class ActividadListAPIView(SoloGetAPIView):
    def get(self, request):
        queryset = (
            Actividad.objects.filter(estadoPublicacion__iexact="publicada")
            .prefetch_related("categorias")
            .order_by("fechaActividad", "id_actividad")
        )

        categoria = request.query_params.get("categoria")
        if categoria:
            if categoria.isdigit():
                queryset = queryset.filter(categorias__id_categoria=int(categoria))
            else:
                queryset = queryset.filter(categorias__nombre__iexact=categoria)

        queryset = queryset.distinct()
        serializer = ActividadPublicaSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ActividadDetailAPIView(SoloGetAPIView):
    def get(self, request, pk):
        actividad = get_object_or_404(
            Actividad.objects.prefetch_related("categorias"),
            id_actividad=pk,
            estadoPublicacion__iexact="publicada",
        )
        serializer = ActividadPublicaSerializer(actividad)
        return Response(serializer.data, status=status.HTTP_200_OK)