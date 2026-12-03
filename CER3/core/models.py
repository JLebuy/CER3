from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Sum


class Categoria(models.Model):
    id_categoria = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50, unique=True)
    descripcion = models.CharField(max_length=200,blank=True) 

    def __str__(self):
        return "Categoría: " + self.nombre


class Actividad(models.Model):
    id_actividad = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=60)
    descripcion = models.CharField(max_length=200, blank=True)
    ubicacion = models.CharField()
    coordenadas = models.CharField() #por especificar
    imagen = models.ImageField(blank=True)
    fechaActividad = models.DateTimeField(auto_now_add=True) #formato
    duracion = models.IntegerField()
    precioPersona = models.IntegerField()
    capacidad = models.IntegerField()
    estadoPublicacion = models.CharField()
    categorias = models.ManyToManyField(
        'Categoria',
        blank=True
    )

    def __str__(self):
        return "Actividad: " + self.nombre


class Reserva(models.Model):
    estados = [('Activa','activa'),('Cancelada','cancelada')]
    id_reserva = models.AutoField(primary_key=True)
    cliente = models.ForeignKey(
        'auth.User',
        on_delete=models.CASCADE
    )
    actividad = models.ForeignKey(
        Actividad,
        on_delete=models.CASCADE
    )
    cantidadParticipantes = models.IntegerField()
    costoTotal = models.IntegerField(
        editable=False,
        default=0
    )
    fechaReserva = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(
        max_length=10,
        choices=estados,
        default='activa'
    )

    def save(self, *args, **kwargs):
        self.costoTotal = (
            self.cantidadParticipantes
            * self.actividad.precioPersona
        )

        super().save(*args, **kwargs)

    def clean(self):
        reservas_activas = Reserva.objects.filter(
            actividad=self.actividad,
            estado='activa'
        )
        if self.pk:
            reservas_activas = reservas_activas.exclude(pk=self.pk)
        ocupados = reservas_activas.aggregate(
            total=Sum('cantidadParticipantes')
        )['total'] or 0
        disponibles = self.actividad.capacidad - ocupados
        if self.cantidadParticipantes <= 0:
            raise ValidationError(
                'La cantidad de participantes debe ser mayor que cero.'
            )
        if self.cantidadParticipantes > disponibles:
            raise ValidationError(
                f'Solo quedan {disponibles} cupos disponibles.'
            )

    def __str__(self):
        return "Reserva " + str(self.id_reserva) + ": " + self.actividad.nombre #username


