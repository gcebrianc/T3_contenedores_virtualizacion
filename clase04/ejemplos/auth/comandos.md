# Comandos esenciales de Keycloak

## 1. Flujos

### 1. URLS

    Iniciar Autorización:

    /realms/demoreal/protocol/openid-connect/auth 

    Conseguir Token:
    /realms/demoreal/protocol/openid-connect/token

    JWKS:
    /realms/demoreal/protocol/openid-connect/certs

    OpenID configuration
    /realms/demoreal/.well-known/openid-configuration

### 1. Authorization Code

    Es necesario crear un usuario.

    El usuario hace un login en el servidor de autorización y recibe un código de un solo uso. Este código es enviado a un backend y es este backend el que solicita un token de acceso. Este token de acceso se supone que se quede guardado del lado del servidor. Este flujo también incluye un refresh token.

    http://localhost:8080/realms/characters/protocol/openid-connect/auth?client_id=character-app&response_type=code&scope=openid&redirect_uri=http://localhost:8000/callback

    curl -X POST "http://localhost:8080/realms/characters/protocol/openid-connect/token" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "client_id=character-app" \
    -d "redirect_uri=http://localhost:8000/callback" \
    -d "code=c63b3950-6c01-269b-a841-649034ea5755.wdYQnWXFvknWRqbjUR89IyL7.d59785e8-4ffa-47c5-8b30-2e3c1249166d" \
    -d "grant_type=authorization_code"

    Al obtener el codigo, hay que hacer una petición para obtener el token:



    Con este token ya podemos llamar a nuestra APP.

### 1. Implicit Flow

    Es necesario crear un usuario.

    curl -X POST "http://localhost:8080/realms/characters/protocol/openid-connect/token" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "client_id=character-app" \
    -d "username=usuario1" \
    -d "password=123456" \
    -d "grant_type=password"

### 1. Client Credentials

    se necesita habilitar la opción y crear un secret.

    curl -X POST "http://localhost:8080/realms/characters/protocol/openid-connect/token" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "client_id=character-app" \
    -d "client_secret=u7JW3nDLcYvXjxtXLB7PQnRLOeHpm7cm5BtYfqBhOyfjOKPSjZXkBiJ5yoQj2WEvAsafJlshQWuvdvRFKBlRCs" \
    -d "grant_type=client_credentials"
