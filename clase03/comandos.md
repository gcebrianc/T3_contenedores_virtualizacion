# Comandos esenciales de Docker pt 3

## 1. Docker compose

    Se crea un fichero de docker compose, el cuál tiene la capacidad de construir y arrancar imagenes, inyectar volumenes y colocar los contenedores en redes. Es una gran herramienta para automatizar nuestra pequeña infraestructura de contenedores. El formato que suele tener el docker-compose.yml es:

    services:
        api:                            ## Este sería el nombre de nuestro contenedor para ser referenciado (llamado) desde otro
            build: ./jwt-app            ## La opción build busca la carpeta que le indiques un Dockerfile y la construye
            container_name: jwt-app     ## Le asigna un nombre fijo al contenedor, y no una concatenación del nombre que suele poner d.compose
            ports:                      ## Puertos que queremos exponer
            - "8000:8000"
            environment:                ## Variables de entorno
                ENV_VAR1: ""
                ENV_VAR": ""
            depends_on:                 ## Dependencia a que el proceso principal del otro contenedor referenciado arranque-
            - mongo

        mongo:
            image: mongo:7              ## En vez de build, se le puede pedir que vaya a descargar de un repositorio.
            container_name: mongo_db
            ports:
            - "27017:27017"
            volumes:
            - mongo_data:/data/db

        volumes:                        ## Volumenes que vayamos a crear
            mongo_data:
            vol_creado:                 ## Volumenes que vayamos a reutilizar
              external: true

        network:                        ## Redes a crear
            red1:

## 1. Comandos OpenSSL

### Generar un secreto aleatorio de 32 bytes en base64 (Se utiliza para el HS256)
    openssl rand -base64 32 

### Generar un par de claves asimétricas para el RS256

    Primero, generamos la clave privada:

        openssl genrsa -out private.pem 2048 

        Podemos inspeccionar toda su matemática con el comando:
            
            openssl rsa -in private.pem -text -noout
        
        Al final el fichero private.pem está en base64. Lo podriamos decodear y nos daría un fichero binario,
        que sigue la estructura PKCS#8

    A partir de de esa clave privada, generamos la pública:

        openssl rsa -in private.pem -pubout -out public.pem

