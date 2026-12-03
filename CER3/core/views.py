from django.shortcuts import render
from .models import Actividad

def inicio(request):

    lista = Actividad.objects.all().order_by('nombre')

    data = {
        "titulo": 'este es mi título',
        "actividades": lista,
    }

    return render(request,'core/inicio.html',data)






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
