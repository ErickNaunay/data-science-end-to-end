# 04.1 Infraestructura como código con Terraform

> Objetivo: levantar la infraestructura de un pipeline con Docker Compose y con Terraform, conectar sus servicios y corregir un cambio que alguien hizo a mano.

**Lectura previa:** ["Infrastructure As Code"](https://martinfowler.com/bliki/InfrastructureAsCode.html), Martin Fowler.

**Referencias:**

- [What Is Infrastructure as Code (IBM), declarativo e imperativo](https://www.ibm.com/think/topics/infrastructure-as-code)
- [Terraform con Docker, tutorial oficial](https://developer.hashicorp.com/terraform/tutorials/docker-get-started)

## Contexto

Si creas una base de datos con clics en una consola, nadie sabe después cómo quedó configurada. Con infraestructura como código, la configuración está en un archivo: se puede revisar, guardar en Git y usar otra vez.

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

Esperar un tiempo fijo con `sleep` falla el día que la base tarda más.

### Plan, estado y cambios manuales

Terraform compara tres cosas: tu código, el estado guardado y lo que existe. Si alguien cambió un recurso a mano, `terraform plan` lo muestra y propone volver a lo que dice el código. Si alguien lo borró, propone crearlo otra vez. El plan no cambia nada: eso lo hace `terraform apply`.

| En el plan | Qué significa |
|---|---|
| `+` | Crea el recurso |
| `~` | Lo cambia sin borrarlo |
| `-/+` | Lo borra y lo crea otra vez |

Revisa los `-/+` antes de aplicar. Al borrar un contenedor se borran también sus datos, salvo que estén en un volumen.

`terraform.tfstate` guarda las contraseñas en texto plano, por eso está en `.gitignore`.

Cuando lo que existe es distinto a lo que dice el código, se llama **drift**. Antes de corregirlo, averigua quién hizo el cambio y por qué.

En un equipo, el archivo de estado se guarda en un lugar compartido que se bloquea mientras alguien lo usa. Así todos trabajan con el mismo estado y dos personas no aplican cambios al mismo tiempo.

### Variables

Los ambientes de pruebas y de producción suelen ser iguales, y solo cambian cosas como el tamaño o el nombre. Esos valores se ponen como variables: el código es uno solo y cada ambiente tiene su archivo de valores. Si en lugar de eso copias la carpeta, un día alguien corrige una copia y olvida la otra.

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

- A) `redis:6379`, porque entre contenedores se usa el nombre del servicio y su puerto interno.
- B) `localhost:6379`, porque dentro de la red de Compose se usa el puerto de la derecha.
- C) `redis:6380`, porque el nombre del servicio cambia y el puerto publicado es el mismo para todos.
- D) `127.0.0.1:6379`, porque los dos contenedores corren en la misma máquina.

<details><summary>Respuesta</summary>

**A.** Dentro del contenedor de `api`, `localhost` y `127.0.0.1` son ese mismo contenedor. El puerto 6380 existe solo para entrar desde tu máquina.

</details>

**2.** Un proceso que carga datos tiene `depends_on: [base]`. A veces funciona, y a veces falla con `connection refused` al conectarse a la base. ¿Cómo lo arreglas?

- A) Escribo el servicio de la base antes que el de la carga, para que Compose la levante primero.
- B) Agrego un `healthcheck` a la base y pedir en `depends_on` la condición `service_healthy`.
- C) Agrego un `sleep 10` antes de la carga, porque la base tarda menos de diez segundos en iniciar.
- D) Agrego `restart: always` a la base, para que vuelva a iniciar cuando rechace una conexión.

<details><summary>Respuesta</summary>

**B.** Compose ya levanta la base primero. El problema es que la base tarda unos segundos en aceptar conexiones, y ese tiempo cambia en cada ejecución. Un `sleep` fijo a veces espera de más y otras veces no alcanza.

</details>

**3.** Terraform creó una base de datos de 20 GB. En una emergencia, alguien la subió a 50 GB desde la consola de la nube y no avisó. Una semana después corres `terraform plan`, y el plan propone volver a 20 GB. ¿Qué haces?

- A) Averiguo por qué la subieron, y después decido si corrijo el código o la base.
- B) Corro `terraform apply`, porque la base tiene que quedar como dice el código.
- C) Cambio el código a 50 GB, porque lo que ya está funcionando no se toca.
- D) Nada, porque `plan` ya devolvió la base a 20 GB al encontrar la diferencia.

<details><summary>Respuesta</summary>

**A.** `plan` solo muestra la diferencia, no cambia nada. Si aplicas sin preguntar, puedes devolver la base al tamaño que causó la emergencia. Si los 50 GB hacían falta, se corrige el código.

</details>

**4.** Cambias una línea del código de Terraform y el plan responde `Plan: 1 to add, 0 to change, 1 to destroy`. El recurso es la base de datos de producción. ¿Qué va a pasar si lo aplicas?

- A) Nada. Ese mensaje aparece cuando el archivo de estado está dañado.
- B) Se crea otra base, se copian los datos y después se borra la primera.
- C) Se borra la base y se crea otra, vacía.
- D) La base queda igual, porque se agrega y se quita la misma cantidad.

<details><summary>Respuesta</summary>

**C.** Hay cambios pequeños, como el nombre, que obligan a crear el recurso otra vez. El plan marca cuál es con `forces replacement`. Terraform no copia los datos: si no hay un respaldo, se pierden.

</details>

**5.** Dos personas de un equipo usan Terraform sobre la misma infraestructura. Cada una guarda `terraform.tfstate` en su computadora. Para arreglarlo, alguien propone subir el archivo al repositorio de Git. ¿Qué harías?

- A) Lo subo a Git en un repositorio privado, porque el único riesgo del archivo son las contraseñas.
- B) Que cada persona conserve el suyo, porque Terraform vuelve a leer los recursos reales en cada plan.
- C) Lo subo a Git, porque así queda versionado y cada persona trabaja con la última copia después de un `pull`.
- D) Lo guardo en un almacenamiento compartido con bloqueo, para que dos personas no apliquen a la vez.

<details><summary>Respuesta</summary>

**D.** El archivo es la memoria de Terraform. Con dos copias, una persona intenta crear lo que la otra ya creó. En Git, las contraseñas quedan en el historial y nadie impide que dos personas apliquen al mismo tiempo, aunque el repositorio sea privado.

</details>

**6.** Tu equipo levanta una base y una ingesta en una máquina con Docker Compose. Ahora tiene que crear la base, la red y los permisos en la nube. Un compañero dice que Terraform hace lo mismo que Compose, con otra forma de escribirlo. ¿Qué le respondes?

- A) Que con Compose hay que escribir los pasos en orden, y con Terraform no.
- B) Que Terraform no deja que alguien cambie un recurso a mano desde la consola.
- C) Que Compose no puede crear redes ni volúmenes, y Terraform sí.
- D) Que Terraform guarda qué recursos creó y te muestra qué va a cambiar antes de hacerlo.

<details><summary>Respuesta</summary>

**D.** Los dos describen cómo tiene que quedar todo, y Compose también crea redes y volúmenes. La diferencia es que Terraform guarda un estado y te enseña un plan, y que además maneja recursos de la nube. Un cambio a mano sigue siendo posible, pero el siguiente plan lo muestra.

</details>

## Entrega

Los ejercicios 2 y 3: `docker-compose.yml`, `main.tf`, `plan_cambio_manual.txt` y la salida de cada `comprobar.sh` en el mensaje del pull request. Hoy vence el [PSet 1](../../psets/pset-01/README.md) y se asigna el [PSet 2](../../psets/pset-02/README.md), que vence en la 07.2.
