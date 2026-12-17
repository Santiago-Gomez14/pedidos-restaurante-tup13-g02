# Pedidos de un restaurante

Proyecto final de Programación 2 · UTN FRLP · TUP13, Grupo 2 · Proyecto 17.

Sistema Django para gestionar mesas, la carta y los pedidos de un restaurante.

## Apps y entidades

| App | Entidad | Datos principales |
| --- | --- | --- |
| `mesas` | `Mesa` | Número y capacidad |
| `platos` | `Plato`, `OpcionPlato` | Carta, preparación y recargos por plato |
| `pedidos` | `Pedido` | Mesa, plato, cantidad, precio aplicado, indicaciones, extras y estado |

## Instalación en Windows

Usamos **Python 3.14.7** y **Django 5.2.19**. Ejecutá los comandos en PowerShell.

```powershell
git clone https://github.com/Santiago-Gomez14/pedidos-restaurante-tup13-g02.git
cd .\pedidos-restaurante-tup13-g02
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requerimientos.txt
```

## Ejecutar el proyecto

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py cargar_demo
.\.venv\Scripts\python.exe manage.py runserver
```

`cargar_demo` carga la carta con precios y se puede repetir sin duplicar platos. Abrí [CornerUp!](http://127.0.0.1:8000/).

## Trabajo con Git

Cada integrante trabaja en su rama `nombre-apellido`.

```powershell
git switch main
git pull --ff-only
git switch -c nombre-apellido
```

Si tu rama ya existe, usá `git switch nombre-apellido`. Después de hacer el commit, subila con `git push -u origin nombre-apellido` y abrí el PR hacia `main`.

## Ejecutar las pruebas

```powershell
.\.venv\Scripts\python.exe manage.py test
```
