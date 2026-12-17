# Pedidos de un restaurante

Proyecto final de Programación 2 · UTN FRLP · TUP13, Grupo 2 · Proyecto 17.

El objetivo del sistema es registrar los pedidos de platos de las mesas de un restaurante. El proyecto se desarrolla con Python y Django.

## Apps y entidades

| App | Entidad | Datos principales |
| --- | --- | --- |
| `mesas` | `Mesa` | Número y capacidad |
| `platos` | `Plato`, `OpcionPlato` | Carta, preparación y recargos por plato |
| `pedidos` | `Pedido` | Mesa, plato, cantidad, precio aplicado, indicaciones, extras y estado |

Cada pedido referencia una mesa y un plato. El alcance incluye alta, listado, detalle, modificación y baja de mesas y platos, y alta, listado y detalle de pedidos.

## Reglas de negocio

- La cantidad pedida debe ser mayor que cero.
- Una mesa cerrada no puede recibir pedidos.
- La mesa debe seguir ocupada por el grupo que abrió la carta al confirmar.
- Las opciones y los precios se comprueban al confirmar el resumen.
- Los estados de un pedido deben seguir un orden fijo.

## Preparación del entorno en Windows

Usamos **Python 3.14.7** y **Django 5.2.19**. Para seguir estos pasos necesitás Git, PowerShell y Visual Studio Code.

### 1. Clonar y abrir el repositorio

Desde PowerShell, ubicado en la carpeta donde querés guardar el proyecto:

```powershell
git clone https://github.com/Santiago-Gomez14/pedidos-restaurante-tup13-g02.git
cd .\pedidos-restaurante-tup13-g02
code .
```

Si ya lo clonaste, abrí tu copia en VS Code. Si `code .` no se reconoce, abrí la carpeta desde **Archivo → Abrir carpeta**.

### 2. Verificar Python y crear el entorno virtual

En la terminal de PowerShell de VS Code, ejecutá:

```powershell
python --version
```

El resultado esperado es `Python 3.14.7`. Si todavía no existe `.venv` dentro del proyecto, crealo:

```powershell
python -m venv .venv
```

Cada integrante tiene su propio entorno virtual.

### 3. Instalar las dependencias

Desde la carpeta que contiene `requerimientos.txt`, ejecutá:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requerimientos.txt
```

`pip` lee el archivo e instala la versión de Django indicada junto con sus dependencias. El comando usa directamente el Python de `.venv`.

### 4. Verificar las versiones

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m django --version
```

Los resultados esperados son `Python 3.14.7` y `5.2.19`, respectivamente.

## Trabajo con Git

Cada integrante trabaja en una rama con su nombre y apellido, en minúsculas,
sin espacios y separados por un guion. Por ejemplo, `santiago-gomez`.

### Crear tu rama por primera vez

Después de clonar el repositorio y antes de editar archivos, ejecutá:

```powershell
git switch main
git pull --ff-only
git switch -c nombre-apellido
git branch --show-current
```

Reemplazá `nombre-apellido` por tus datos. Los dos primeros comandos
te ubican en `main` y la actualizan con los cambios de GitHub. El tercero
crea tu rama y te cambia a ella. El último confirma en qué rama estás.

Si tu rama ya existe en tu computadora, entrá con `git switch nombre-apellido`.

### Compartir tus cambios

Después de hacer el primer commit en tu rama, subila a GitHub:

```powershell
git push -u origin nombre-apellido
```

Cuando el cambio esté listo para revisar, abrí un pull request desde tu rama
hacia `main`.

## Ejecutar el proyecto

Una vez que `manage.py` esté incorporado al repositorio, ejecutá estos comandos desde la carpeta que lo contiene:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

`migrate` aplica las migraciones a la base de datos local. `runserver` inicia el servidor de desarrollo. Abrí `http://127.0.0.1:8000/` en el navegador. Para detener el servidor, presioná `Ctrl + C` en la terminal.

## Ejecutar las pruebas

Cuando los tests estén incorporados, ejecutá desde la carpeta de `manage.py`:

```powershell
.\.venv\Scripts\python.exe manage.py test
```

## Preparar la carta del restaurante

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py cargar_demo
```

La carga incorpora los precios en pesos argentinos de diciembre de 2026.
Las salsas se ofrecen como opciones de las pastas y quedan desactivadas como
platos independientes. En Platos se puede editar el precio y la disponibilidad.
En el administrador de Django se configuran las variantes, guarniciones,
salsas, ingredientes y extras para cada plato. Un recargo de cero indica que
la opción está incluida.

Cada entrada importada tiene un código estable. Al repetir el comando,
los platos importados y sus opciones conservan las ediciones del restaurante.
Si ya existe un plato manual con el mismo nombre, el comando avisa y lo conserva.
Para completar los platos que se habían importado con precio pendiente, ejecutá
`cargar_demo --completar-pendientes`. Esa opción aplica el precio de la carta y
completa las opciones pendientes de esos platos, conservando recargos ya cargados.

### Decisiones y confirmaciones de la carta

- Las dos apariciones de la milanesa napolitana se representan con una entrada
  y las variantes pollo y ternera. Se identifica el sándwich frío en las
  entradas que comparten nombre con un plato frío.
- Cada hamburguesa y sándwich caliente de esa familia incluye papas rústicas
  con cualquiera de sus variantes. La entrada «Milanes de pollo o ternera»
  se representa con un sándwich por tipo de carne, cada uno con sus cuatro
  variantes. Los tres primeros artesanales incluyen papas noisette y cada
  Candilito incluye las papas fritas indicadas en su descripción.
- Las rabas están en Platos calientes. La carne de estofado se ofrece con las
  pastas, igual que las otras opciones de Salsas. Cada pasta admite cualquiera
  de esas opciones. Las guarniciones se cobran aparte para las milanesas, la
  pechuga a la plancha y la parrilla.
- En las ensaladas se puede cambiar una verdura por otra sin cargo cuando la
  carta identifica los ingredientes de la preparación. Los extras se cobran
  aparte. Los panqueques se cargan a $8.500 de base, con dulce de leche o crema
  a $2.000 cada uno. El flan admite los mismos dos agregados. La bocha de
  helado se puede sumar a panqueques, porción de torta o ensalada de frutas.

### Probar el recorrido

1. Abrí el salón, ubicá clientes en la Mesa 4 y entrá a su ficha. Elegí
   **Tomar pedido**. La carta tiene que mostrar **Mesa 4**.
2. Agregá una Florencia habitual. Personalizá la segunda, quitá las aceitunas
   negras, marcá **Alergia informada** y escribí lo que dijo el cliente.
   En **Revisar pedido** deberían aparecer dos líneas y un solo aviso.
3. Enviá el pedido y abrí **Cocina**. Avanzá el estado de la línea con alergia y
   abrí su detalle. La indicación y el aviso deben seguir asociados a esa línea.
4. Editá el precio de Florencia en el catálogo de prueba y volvé a abrir el
   pedido. El detalle debe mostrar el importe registrado al confirmar. Los
   pedidos anteriores a esta mejora muestran el precio histórico como pendiente
   de registro.
