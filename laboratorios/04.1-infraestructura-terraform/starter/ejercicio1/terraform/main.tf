# La misma infraestructura, con Terraform. La clave llega en la variable
# TF_VAR_pg_password.

terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 4.0"
    }
  }
}

provider "docker" {}

variable "pg_password" {
  type      = string
  sensitive = true
}

resource "docker_network" "red_taxis" {
  name = "red-taxis"
}

resource "docker_volume" "datos_postgres" {
  name = "datos-postgres"
}

resource "docker_image" "postgres" {
  name         = "postgres:17"
  keep_locally = true # terraform destroy no borra la imagen descargada
}

resource "docker_image" "ingesta" {
  name = "taxis-ingesta:local"
  build {
    context = "${path.module}/../"
  }
}

resource "docker_container" "pg_database" {
  name  = "pg-database"
  image = docker_image.postgres.image_id

  env = [
    "POSTGRES_USER=taxi_user",
    "POSTGRES_PASSWORD=${var.pg_password}",
    "POSTGRES_DB=taxi_db",
  ]

  ports {
    internal = 5432
    external = 5432
  }

  networks_advanced {
    name    = docker_network.red_taxis.name
    aliases = ["pg-database"]
  }

  # TODO 4: monta docker_volume.datos_postgres en /var/lib/postgresql/data y
  # limita la memoria del contenedor a 512 MB.

  # TODO 5: agrega el healthcheck y wait = true. Terraform no sigue con la
  # ingesta hasta que la base este lista.
}

resource "docker_container" "ingesta" {
  name  = "ingesta"
  image = docker_image.ingesta.image_id

  # La ingesta carga los datos y termina. Sin esto, cada plan propone volver
  # a arrancarla.
  must_run = false

  env = [
    "PG_HOST=pg-database",
    "PG_PORT=5432",
    "PG_USER=taxi_user",
    "PG_PASSWORD=${var.pg_password}",
    "PG_DATABASE=taxi_db",
    "PG_TABLE=viajes_taxi",
  ]

  networks_advanced {
    name = docker_network.red_taxis.name
  }

  depends_on = [docker_container.pg_database]
}
