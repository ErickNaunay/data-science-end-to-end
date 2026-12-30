# Ejercicio 3: la base de una clinica, con Terraform.

terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 4.0"
    }
  }
}

provider "docker" {}

variable "clave" {
  type      = string
  sensitive = true
}

resource "docker_image" "postgres" {
  name         = "postgres:17"
  keep_locally = true # terraform destroy no borra la imagen descargada
}

resource "docker_volume" "datos" {
  name = "clinica-datos"
}

resource "docker_container" "base" {
  name  = "clinica-base"
  image = docker_image.postgres.image_id

  env = [
    "POSTGRES_USER=clinica",
    "POSTGRES_PASSWORD=${var.clave}",
    "POSTGRES_DB=clinica",
  ]

  ports {
    internal = 5432
    external = 5434
  }

  # TODO 1: monta docker_volume.datos en /var/lib/postgresql/data.

  # TODO 2: limita la memoria a 256 MB, con memory y memory_swap.

  # TODO 3: agrega el healthcheck y wait = true.
}
