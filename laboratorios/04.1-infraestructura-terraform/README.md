# 04.1 Infraestructura como código con Terraform

> Objetivo: levantar la infraestructura de un pipeline con Docker Compose y con Terraform, conectar sus servicios y corregir un cambio que alguien hizo a mano.

**Lectura previa:** ["Infrastructure As Code"](https://martinfowler.com/bliki/InfrastructureAsCode.html), Martin Fowler.

**Referencias:**

- [What Is Infrastructure as Code (IBM), declarativo e imperativo](https://www.ibm.com/think/topics/infrastructure-as-code)
- [Terraform con Docker, tutorial oficial](https://developer.hashicorp.com/terraform/tutorials/docker-get-started)

## Contexto

Crear una base de datos desde una consola no deja registro de cómo quedó. Con infraestructura como código, la descripción vive en un archivo que se revisa, se versiona y se puede repetir.

| | Docker Compose | Terraform |
|---|---|---|
| Qué describe | Contenedores de una máquina | Cualquier recurso: contenedores, bases en la nube, permisos |
| Compara con lo que existe | No muestra un plan antes de actuar | `terraform plan` muestra qué va a cambiar |
| Guarda un estado | No | Sí, en `terraform.tfstate` |
| Uso en el curso | Desarrollo en tu máquina | Infraestructura que se mantiene |

### Red entre contenedores

Compose crea una red y cada servicio se encuentra por su nombre. Dentro de un contenedor, `localhost` es ese mismo contenedor.

`ports: "5433:5432"` publica el puerto hacia tu máquina. Desde tu laptop entras por `localhost:5433`. Desde otro contenedor entras por `base:5432`.

### Espera de la base

`depends_on` espera a que el contenedor arranque. Postgres tarda unos segundos más en aceptar conexiones. Hay dos formas de resolverlo:

- Un `healthcheck` con `pg_isready` y la condición `service_healthy`.
- Reintentos en el código que se conecta.

Un `sleep` fijo falla el día que la base tarda más.

### Plan, estado y cambios manuales

Terraform compara tres cosas: tu código, el estado guardado y lo que existe. Si alguien cambió un recurso a mano, `terraform plan` lo muestra y propone volver a lo que dice el código. El plan no cambia nada: eso lo hace `terraform apply`.

| En el plan | Qué significa |
|---|---|
| `+` | Crea el recurso |
| `~` | Lo cambia sin borrarlo |
| `-/+` | Lo borra y lo crea otra vez |

Revisa los `-/+` antes de aplicar. Un contenedor se puede recrear. Si los datos no están en un volumen, se van con él.

`terraform.tfstate` guarda las contraseñas en texto plano, por eso está en `.gitignore`.

La diferencia entre lo que dice el código y lo que existe se llama **drift**. Antes de corregirla, averigua quién hizo el cambio y por qué.

En un equipo, el estado se guarda en un lugar compartido con bloqueo. Así todos ven la misma infraestructura y dos personas no aplican cambios a la vez.

### Variables

Pruebas y producción suelen ser iguales, con distinto tamaño o nombre. Con variables, el código es uno solo y cada ambiente tiene su archivo de valores. Si copias la carpeta, tarde o temprano un arreglo llega a una copia y no a la otra.

## Preparación

Comprueba `docker compose version` y `terraform -version`. En el Codespace ya están instalados.

## Ejercicio 1: base y carga de viajes de taxi

**Carpeta:** [`starter/ejercicio1/`](./starter/ejercicio1/). Postgres recibe 900 000 viajes de taxi de Nueva York. Primero con Compose y después con Terraform.

Copia `.env.example` como `.env`, escribe una clave y levanta los servicios:

```
cp .env.example .env
docker compose up -d --build
docker compose logs -f ingesta
```

1. La ingesta falla porque busca la base en `localhost`. Corrige el host (`TODO 1`), baja los servicios con `docker compose down` y levántalos otra vez. Ahora falla con `Connection refused`: la base arranca vacía, tarda unos segundos en aceptar conexiones y la ingesta llega antes.
2. Agrega el `healthcheck` y la condición `service_healthy` (`TODO 2`). Baja y levanta otra vez: la ingesta espera a la base y carga los viajes.
3. Baja los servicios con `docker compose down` y levanta solo la base con `docker compose up -d pg-database`, para que la carga no corra otra vez. Los viajes ya no están. Agrega el volumen (`TODO 3`), carga con `docker compose up -d` y repite: ahora siguen ahí.
4. Entra a pgAdmin en el puerto 8085 (`admin@example.com` / `admin123`). El host es `pg-database` y el puerto 5432. Cuenta los viajes por mes:

```sql
SELECT mes_origen, count(*) FROM viajes_taxi GROUP BY mes_origen ORDER BY mes_origen;
```

5. Borra todo con `docker compose down -v` y pasa a `terraform/`. Completa el volumen, la memoria (`TODO 4`) y la espera (`TODO 5`):

```
export TF_VAR_pg_password=<tu clave>
terraform init
terraform plan
terraform apply
```

6. Cambia la memoria a mano y mira el plan. Vuelve al estado del código con `terraform apply`:

```
docker update --memory 1024m --memory-swap 1024m pg-database
terraform plan
```

7. Cambia el puerto externo a 5436 en `main.tf`. El plan dice `must be replaced`. Aplica y comprueba que los viajes siguen ahí, porque están en el volumen.
8. Termina con `terraform destroy`.

## Ejercicio 2: red, nombres y espera con Compose

**Carpeta:** [`starter/ejercicio2/`](./starter/ejercicio2/). Una tienda carga sus ventas en una base. Así como está, la carga falla.

1. Saca la clave de `docker-compose.yml` y pásala a `.env` (`TODO 1`).
2. Corrige el host y el puerto con los que la carga busca la base (`TODO 2`).
3. Agrega a la base el `healthcheck` con `pg_isready` (`TODO 3`).
4. Haz que la carga espere a que la base esté `healthy`, con la condición `service_healthy` (`TODO 4`).
5. Agrega un volumen para que los datos sobrevivan a `docker compose down` (`TODO 5`).

Levanta los servicios con `docker compose up -d --build` y comprueba con `bash comprobar.sh`.

## Ejercicio 3: Terraform y un cambio manual

**Carpeta:** [`starter/ejercicio3/`](./starter/ejercicio3/). La base de una clínica.

1. Monta el volumen (`TODO 1`).
2. Limita la memoria a 256 MB (`TODO 2`).
3. Agrega el `healthcheck` y la espera (`TODO 3`). Define `TF_VAR_clave`, corre `terraform init` y `terraform apply`, y crea una tabla con dos pacientes:

```
docker exec clinica-base sh -c 'PGPASSWORD=$POSTGRES_PASSWORD psql -h localhost -U clinica -d clinica -c "CREATE TABLE pacientes (id int); INSERT INTO pacientes VALUES (1), (2)"'
```

4. Alguien sube la memoria a mano. Guarda el plan en un archivo y después corrige con `terraform apply`:

```
docker update --memory 1024m --memory-swap 1024m clinica-base
terraform plan -no-color > plan_cambio_manual.txt
```

5. Cambia el puerto externo a 5435 en `main.tf`. Lee el plan, aplica y comprueba que los dos pacientes siguen en la tabla. Corre `terraform plan` una vez más: debe decir que no hay cambios.

Comprueba con `bash comprobar.sh` y termina con `terraform destroy`.

## Preguntas

**1.** En un archivo de Docker Compose, el servicio `redis` publica los puertos `6380:6379`. El servicio `api` está en el mismo archivo y falla al conectarse a `localhost:6380`. Desde tu máquina, esa misma dirección funciona. ¿Qué dirección debe usar `api`?

- A) `localhost:6379`, porque dentro de la red de Compose se usa el puerto de la derecha.
- B) `127.0.0.1:6379`, porque los dos contenedores corren en la misma máquina.
- C) `redis:6380`, porque el nombre del servicio cambia y el puerto publicado es el mismo para todos.
- D) `redis:6379`, porque entre contenedores se usa el nombre del servicio y su puerto interno.

<details><summary>Respuesta</summary>

**D.** Dentro del contenedor de `api`, `localhost` y `127.0.0.1` son ese mismo contenedor. El puerto 6380 existe solo para entrar desde tu máquina.

</details>

**2.** Un proceso de carga tiene `depends_on: [base]`. En una de cada cinco ejecuciones falla con `connection refused`. En las otras cuatro funciona. ¿Qué cambio corrige la causa?

- A) Agregar un `healthcheck` a la base y pedir en `depends_on` la condición `service_healthy`.
- B) Agregar `restart: always` a la base, para que vuelva a iniciar cuando rechace una conexión.
- C) Escribir el servicio de la base antes que el de la carga, para que Compose la levante primero.
- D) Agregar un `sleep 10` antes de la carga, porque la base tarda menos de diez segundos en iniciar.

<details><summary>Respuesta</summary>

**A.** Compose ya levanta la base primero. El problema es que un contenedor iniciado todavía no acepta conexiones, y ese tiempo cambia en cada ejecución. Un `sleep` fijo a veces espera de más y otras veces no alcanza.

</details>

**3.** Terraform creó una base con 20 GB. Para salir de una emergencia, alguien la subió a 50 GB desde la consola de la nube y no avisó. Una semana después, corres `terraform plan`. ¿Qué muestra y qué deberías hacer?

- A) Que la base tiene 50 GB y el código dice 20. Corro `apply` para que la infraestructura vuelva a ser la del código.
- B) Que la base tiene 50 GB y el código dice 20. Averiguo por qué cambió antes de decidir cuál de los dos corregir.
- C) Ningún cambio, porque Terraform compara el código con su archivo de estado y ahí la base sigue en 20 GB.
- D) Ningún cambio, porque `plan` actualizó el código a 50 GB al leer cómo está la base.

<details><summary>Respuesta</summary>

**B.** Esa diferencia se llama drift. `plan` consulta el recurso real, muestra la diferencia y no toca nada. Aplicar sin preguntar puede devolver la base al tamaño que causó la emergencia. Si los 50 GB son correctos, se cambia el código.

</details>

**4.** Cambias una línea del código de Terraform y el plan responde `Plan: 1 to add, 0 to change, 1 to destroy`. El recurso es la base de datos de producción. ¿Cómo lo interpretas?

- A) El archivo de estado está dañado. Lo borro para que Terraform vuelva a reconocer la base.
- B) Va a crear una copia y después borrar la original, así que los datos pasan solos de una a la otra.
- C) Va a borrar la base y crear otra. Busco qué atributo obliga a reemplazarla y dónde están los respaldos.
- D) Agrega y quita la misma cantidad de recursos, así que la base queda igual que antes y se puede aplicar.

<details><summary>Respuesta</summary>

**C.** Un cambio pequeño, como el nombre, puede obligar a reemplazar el recurso. El plan marca ese atributo con `forces replacement`. La base nueva empieza vacía. Borrar el estado lo empeora: Terraform olvida que la base existe e intenta crear otra.

</details>

**5.** Dos personas de un equipo usan Terraform sobre la misma infraestructura. Cada una guarda `terraform.tfstate` en su computadora. Para arreglarlo, alguien propone subir el archivo al repositorio de Git. ¿Qué conviene?

- A) Subirlo a Git en un repositorio privado, porque el único riesgo del archivo son las contraseñas.
- B) Que cada persona conserve el suyo, porque Terraform vuelve a leer los recursos reales en cada plan.
- C) Subirlo a Git, porque así queda versionado y cada persona trabaja con la última copia después de un `pull`.
- D) Guardarlo en un almacenamiento compartido con bloqueo, para que dos personas no apliquen a la vez.

<details><summary>Respuesta</summary>

**D.** El archivo es la memoria de Terraform. Con dos copias, una persona intenta crear lo que la otra ya creó. En Git, las contraseñas quedan en el historial y nadie impide que dos personas apliquen al mismo tiempo, aunque el repositorio sea privado.

</details>

**6.** Un equipo tiene el mismo proyecto de Terraform copiado en dos carpetas: `pruebas` y `produccion`. Solo cambian el tamaño de la base y el nombre de la red. Ya pasó dos veces que un arreglo llegó a una carpeta y no a la otra. ¿Qué diseño corrige la causa?

- A) Una sola carpeta para los dos ambientes, con el tamaño de producción en ambos para que sean idénticos.
- B) Las dos carpetas, con una prueba automática que compare los archivos y avise cuando sean distintos.
- C) Un solo código, con el tamaño y el nombre como variables, y un archivo de valores para cada ambiente.
- D) Las dos carpetas, con un `output` en cada una que muestre el tamaño y el nombre que se usaron.

<details><summary>Respuesta</summary>

**C.** Mientras haya dos copias, alguien va a olvidar una. Con variables, el código es el mismo y cambia solo lo que tiene que cambiar. La prueba que compara avisaría siempre, porque las carpetas son distintas a propósito.

</details>

## Entrega

Los ejercicios 2 y 3: `docker-compose.yml`, `main.tf`, `plan_cambio_manual.txt` y la salida de cada `comprobar.sh` en el mensaje del pull request. Hoy vence el [PSet 1](../../psets/pset-01/README.md) y se asigna el [PSet 2](../../psets/pset-02/README.md), que vence en la 07.2.
