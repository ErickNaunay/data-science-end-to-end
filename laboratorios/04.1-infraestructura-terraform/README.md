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

**1.** En Compose, `redis` publica `6380:6379`. El servicio `api` está en el mismo archivo. ¿Con qué dirección se conecta `api` a Redis?

- A) `localhost:6380`, que es el puerto publicado.
- B) `127.0.0.1:6379`, que es el puerto interno.
- C) `redis:6380`, el nombre del servicio y el puerto publicado.
- D) `redis:6379`, el nombre del servicio y su puerto interno.

<details><summary>Respuesta</summary>

**D.** El puerto publicado es para entrar desde la máquina. Entre contenedores se usa el nombre y el puerto en el que el servicio escucha.

</details>

**2.** Un servicio tiene `depends_on: [base]` y falla en una de cada cinco ejecuciones con `connection refused`. ¿Qué arregla la causa?

- A) Agregar un `healthcheck` a la base y esperar `service_healthy`.
- B) Poner el servicio de la base primero en el archivo YAML.
- C) Agregar un `sleep 5` antes del comando que se conecta.
- D) Publicar el puerto de la base para que el servicio la encuentre.

<details><summary>Respuesta</summary>

**A.** El orden de arranque ya es correcto. Lo que falta es saber cuándo la base acepta conexiones, y ese tiempo cambia en cada ejecución.

</details>

**3.** Alguien cambió desde la consola el tamaño de una base que está declarada en Terraform. ¿Qué hace `terraform plan`?

- A) Actualiza los archivos `.tf` con el tamaño nuevo que encontró.
- B) No muestra nada, porque el cambio no pasó por Terraform.
- C) Muestra la diferencia y propone volver al valor del código, sin aplicarlo.
- D) Vuelve al valor del código y muestra el resultado en pantalla.

<details><summary>Respuesta</summary>

**C.** `plan` lee el estado real del recurso. Si el tamaño nuevo es el correcto, hay que cambiar el código. Si no, `apply` lo revierte.

</details>

**4.** Un plan dice `Plan: 1 to add, 0 to change, 1 to destroy` para la base de datos de producción. ¿Qué haces antes de aplicar?

- A) Aplicarlo, porque agrega y destruye la misma cantidad de recursos.
- B) Borrar el archivo de estado, para que Terraform no destruya nada.
- C) Correr el plan otra vez, porque ese resultado indica un error temporal.
- D) Revisar qué atributo obliga a reemplazarla y dónde quedan los datos.

<details><summary>Respuesta</summary>

**D.** Un cambio pequeño en el código puede obligar a crear el recurso otra vez. El plan marca el atributo con `forces replacement`. Si no hay respaldo, los datos se pierden.

</details>

**5.** ¿Por qué `terraform.tfstate` no va al repositorio?

- A) Porque Terraform lo genera distinto en cada máquina y nadie lo usa.
- B) Porque puede tener contraseñas en texto plano y dos personas lo pisarían.
- C) Porque pesa demasiado cuando la infraestructura tiene más de diez recursos.
- D) Porque GitHub no permite archivos que cambian con cada ejecución.

<details><summary>Respuesta</summary>

**B.** En un equipo, el estado se guarda en un lugar compartido con bloqueo, como un bucket. Así dos personas no aplican cambios a la vez.

</details>

**6.** ¿Qué ventaja da tener la infraestructura en archivos versionados, frente a una guía escrita con los pasos?

- A) Que los archivos evitan que alguien haga cambios desde la consola.
- B) Que la infraestructura corre más rápido cuando se crea desde código.
- C) Que se puede repetir igual y comparar lo que hay con lo que debería haber.
- D) Que el proveedor de nube cobra menos por recursos creados con código.

<details><summary>Respuesta</summary>

**C.** Una guía se desactualiza y cada persona la interpreta distinto. El código no impide cambios manuales, pero permite detectarlos.

</details>

## Entrega

Los ejercicios 2 y 3: `docker-compose.yml`, `main.tf`, `plan_cambio_manual.txt` y la salida de cada `comprobar.sh` en el mensaje del pull request. Hoy vence el [PSet 1](../../psets/pset-01/README.md) y se asigna el [PSet 2](../../psets/pset-02/README.md), que vence en la 07.2.
