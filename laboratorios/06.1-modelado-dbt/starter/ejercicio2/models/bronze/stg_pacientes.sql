select PacID as paciente_id, nombre, anio_nac as anio_nacimiento
from {{ source('raw', 'pacientes') }}
