select libro_id, titulo, genero from {{ source('raw', 'libros') }}
