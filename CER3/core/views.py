from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Actividad, Reserva
from .forms import ReservaForm
from .services import obtener_clima_actividad
from django.contrib.auth import logout
from django.shortcuts import redirect


def cerrar_sesion(request):
    logout(request)
    return redirect("inicio")


def inicio(request):

    lista = Actividad.objects.all().order_by('nombre')

    for act in lista:
        act.clima = obtener_clima_actividad(act)

    data = {
        "titulo": 'Explora nuestras experiencias turísticas',
        "actividades": lista,
    }

    return render(request,'core/inicio.html',data)


def descripcion(request):

    id_actividad = request.GET.get('id')
    actividad = Actividad.objects.get(
        id_actividad=id_actividad
    )

    clima = obtener_clima_actividad(actividad)

    data = {
        'actividad': actividad,
        'clima':clima,
    }

    return render(request,'core/descripcion.html',data)


def login(request):

    return render(request,'registration/login.html')


@login_required
def reservar(request):

    id_actividad = request.GET.get('id')

    actividad = Actividad.objects.get(
        id_actividad=id_actividad
    )

    reserva_exitosa = False

    if request.method == 'POST':

        reserva_inicial = Reserva(
            cliente=request.user,
            actividad=actividad
        )

        formulario = ReservaForm(
            request.POST,
            instance=reserva_inicial
        )

        if formulario.is_valid():
            formulario.save()
            reserva_exitosa = True

    else:
        formulario = ReservaForm()

    data = {
        'actividad': actividad,
        'formulario': formulario,
        'reserva_exitosa': reserva_exitosa,
    }

    return render(request,'core/reservar.html',data)


@login_required
def mis_reservas(request):

    lista_reservas = Reserva.objects.filter(
        cliente=request.user
    ).order_by('-fechaReserva')

    data = {
        'reservas': lista_reservas,
    }

    return render(
        request,'core/mis_reservas.html',data)


@login_required
def cancelar_reserva(request):

    id_reserva = request.GET.get('id')

    reserva = Reserva.objects.get(
        id_reserva=id_reserva,
        cliente=request.user
    )

    if request.method == 'POST':
        reserva.estado = 'cancelada'
        reserva.save()
        cancelacion_exitosa = True
    else:
        cancelacion_exitosa = False

    data = {
        'reserva': reserva,
        'cancelacion_exitosa': cancelacion_exitosa,
    }

    return render(request,'core/cancelar_reserva.html',data)