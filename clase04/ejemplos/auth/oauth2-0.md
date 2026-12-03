# Oauth 2.0

## 1. Conceptos

### 1. Roles

    En Oauth 2.0 se definen cuatro (4) roles para todos los usuarios/aplicaciones que participan
    en el proceso. Estos son:

        * Resource Owner (Propietario del recurso/datos): Como en practicamente todas las aplicaciones que usamos,
        una de las piezas más importantes son los datos de cada usuario. Este rol define quien es el dueño de
        los datos en cada aplicación. Normalmente somos nosotros los usuarios (yo soy dueño de mis fotos en instagram, de mis tweets en X, etc...).

        * Cliente: Es un nombre engañoso ya que podemos pensar que cliente somos "nosotros". Este rol se reserva para la aplicación que quiere acceder a los recursos/datos que nos pertenecen. Necesita que le 
        demos permisos para llamar en nuestro nombre a nuestros recursos.

        * Authorization Server: Esta es la pieza que se encarga de verificar quienes somos nosotros. Normalmente se usa clave contraseña para hacer el login. Cuando ha verificado nuestras credenciales, nos pregunta si queremos emitir un token con los permisos solicitados por el Cliente.

        * Resource Server: Es el servidor en donde están protegidos nuestros datos. Nos exige un token para poder devolver los datos.

    Ejemplo:

        Una aplicación que quiera usar nuestras fotos de google drive para hacer calendarios de navidad. Los roles serian:

        * Resource owner: nosotros, son nuestras fotos...
        * Cliente: la aplicación que quiere usar nuestras fotos.
        * Authorization Server: Google, google es el responsable de drive.
        * Resource Server: Drive, allí están nuestras fotos.

        Yo entraria a la aplicación de generar calendarios, le diría "quiero que uses mis fotos de drive", esta aplicación me redirigiría a Google para que haga login, luego de hacer login google me pediriía confirmacion para dar permisos de lectura sobre Drive.

        Al decir que todo ok, google me redirige a la aplicacion indicando en la url el codigo necesario para recuperar el token. Si todo ha ido bien, la aplicación llamará a drive con ese token.

    No es necesario que exista un tercero para aplicar oauth 2.0, podemos montar un servidor asi en nuestros servidores y adaptar la arquitectura interna para utilizar este flujo.


### 1. Tipos de flujos (Grants)

    En OAuth 2.0, el objetivo principal es obtener un token (normalmente un access token) con los permisos necesarios para acceder a recursos protegidos. A los distintos mecanismos para conseguir ese intercambio se les llama flujos o grants.

        Authorization Code: Es el flujo estándar para aplicaciones web que cuentan con un backend capaz de guardar credenciales de forma segura. El cliente redirige al usuario al servidor de autorización; tras autenticarse y dar su consentimiento, el servidor redirige de vuelta a la aplicación con un código de autorización en la URL. Después, la aplicación intercambia ese código (junto con sus credenciales de cliente) directamente con el servidor para recibir el token.

        Authorization Code + PKCE: Añade una capa de protección adicional al intercambio del código. Al iniciar el flujo, el cliente genera un secreto aleatorio (code verifier), deriva un hash (code challenge) y envía ese hash al servidor de autorización. Cuando el usuario regresa con el código y el cliente solicita el token, envía el secreto original (code verifier); el servidor calcula el hash y comprueba que coincide con el enviado al principio. Así, aunque un tercero intercepte el código, no podrá canjearlo sin el secreto original. Hoy se recomienda usar PKCE en aplicaciones web, móviles y de una sola página (SPA).

        Implicit: Este no se recomienda ya que devuelve directamente el token al cliente. Si te roban este Token, pueden hacer llamadas a tus datos y servicios.

        Client Credentials Grant Type: Este se utiliza para servidores que pueden almacenar secretos de una manera segura. No requiere interacción humana, el servidor otorga lo que se conoce como clientid y un client secret para conseguir un token.

        Refresh Token Grant: Es un flujo que nos permite refrescar el token que nos dieron para obtener uno nuevo y no caducado. Es un mecanismo interesante ya que cuando otorgamos token, no le podemos invalidar, por lo que es importante ponerle fecha de caducidad. Pero obligar a los usuarios a hacer login cada x tiempo es molesto, por lo que es mejor utilizar este metodo para refrescar sesióm.