from django.shortcuts import render
from .models import Actividad, Reserva
from .forms import ReservaForm


def inicio(request):

    lista = Actividad.objects.all().order_by('nombre')

    data = {
        "titulo": 'este es mi título',
        "actividades": lista,
    }

    return render(request,'core/inicio.html',data)


def descripcion(request):

    id_actividad = request.GET.get('id')
    actividad = Actividad.objects.get(
        id_actividad=id_actividad
    )

    data = {
        'actividad': actividad,
    }

    return render(request,'core/descripcion.html',data)


def login(request):

    return render(request,'registration/login.html')


def reservar(request):

    id_actividad = request.GET.get('id')
    actividad = Actividad.objects.get(
        id_actividad=id_actividad
    )

    if request.method == 'POST':
        formulario = ReservaForm(request.POST)
        print("Formulario enviado")
    else:
        formulario = ReservaForm()

    data = {
        'actividad': actividad,
        'formulario': formulario,
    }

    return render(request,'core/reservar.html',data)



    






#if orden == 'categoria':
#        lista = Patrimonial.objects.all().order_by('id_categoria__nombre', 'nombre')
#        mensaje = "Volver a orden por defecto"
#        url = "?"
#    else:
#        lista = Patrimonial.objects.all().order_by('id_patrimonial')
#        mensaje = "Ordenar por categoría"
#        url = "?orden=categoria"
#
#    categoria_id = request.GET.get('categoria')
#    if categoria_id:
#        lista = lista.filter(
#            id_categoria=categoria_id
#        )
