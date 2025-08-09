import calendar


def mostrar_calendario(mes, anno):
    print(calendar.month(anno, mes))


tareas = {}


def agregar_tarea(dia, mes, anno, descripcion):
    fecha = f"{dia:02d}/{mes:02d}/{anno}"
    if fecha not in tareas:
        tareas[fecha] = []
    tareas[fecha.append(descripcion)]
    print(f'tarea agregada para el {fecha}: {descripcion}')


def mostrar_tareas(dia, mes, anno):
    fecha = f"{dia:02d}/{mes:02d}/{anno}"
    if fecha in tareas:
        print(f"tareas para el {fecha}")
        for i, tarea in enumerate(tareas[fecha], 1):
            print(f"{i}. {tarea}")
    else:
        print(f"no hay tareas para la fecha {fecha}")
