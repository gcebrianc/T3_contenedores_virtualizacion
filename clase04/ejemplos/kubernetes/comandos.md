# Comandos esenciales de Docker pt 4

## 1. Container Registries

### Docker Hub
Hasta ahora, hemos utilizado docker hub para descargar imagenes, pero también nos permite tener un repositorio de imagenes privadas y muchos publicos. Para desplegar nuestras imagenes en nuestros repositorios, necesitamos hacer un login primero con:

    docker login -u <nuestro usuario>

Los nombres de los repositorios que creemos suelen tener este formato : <nuestro usuario>/<nombre del repo>. Para poder pushear una imagen en este, primero hay que tagearla correctamente. Por ejemplo, tenemos nuestra imagen api-jwt en local, luego creamos un repo llamado jwt-app. El comando sería:

    docker tag api-jwt joseagcv/jwt-app:<etiqueta opcional>

Luego, para publicarla:

    docker push joseagcv/jwt-app:<etiqueta opcional>

y ya le tendriamos!

### Digital Ocean  

Ofrece servicios en la nube. Los proveedores de servicios en la nube suelen tener repositorios de imagenes también. En nuestro caso, voy a crear un repositorio de imagenes en Digital Ocean.

Para logarme necesito crear un token con permisos de registry y luego:

    docker login registry.digitalocean.com -u joseagcv@gmail.com

El formato de la tag debe ser registry.digitalocean.com/<nombre de mi repo>/<nombre de mi imagen>:<tag opcional>


## 1. Kubernetes

### introducción

Un cluster de kubernetes se compone de dos tipos de nodos:

    *   Control Plane (masters): En los master vive el cerebro y la memoria del funcionamiento de todo el cluster. Se compone de varias máquinas por tema de redundancia, pero sincroniza su base de datos (etcd) entre las máquinas. Posee otras piezas a parte de etcd, tales como el apiserver (el API que expone para interactuar con el cluster), el scheduler (quien se encarga de planificar y arrancar las pods del cluster), entre otras...

    *   workers: Son las máquinas designadas a ejecutar los pods del cluster. Tiene 3 piezas importantes, la primera es el container runtime (el encargado de ejecutar contenedores en la máquina), el kube-proxy (tiene las reglas de networking) y kubelet (orquesta contenedores en local, es decir, el mini cerebro en cada nodo)

    https://kubernetes.io/docs/concepts/overview/components/
    https://kubernetes.io/docs/concepts/architecture/

    La herramienta para interactuar con Kubernetes por medio de linea de comando es kubectl.

    Para ver el detalle de nuestro cluster:

        kubectl cluster-info

    Nos debería devolver informacón sobre dos servicios expuestos. Uno es es el control plane, la puerta de entrada a el cluster.
    Cada vez que interactuamos con el cluster para pedir información u ordenar un despliegue, hablamos con esta pieza.



### Namespaces

    Es una agrupación lógica dentro de cluster. Sirve para separar servicios logicamente, control de roles con los service accounts y establecer cuotas
    de máximo consumo por namespaces.

    Si no indicamos nada, estamos en el namespace default. Para crear un namespace:

        kubectl create namespace  <namespace>

    Para establecer el namespace a usar en el kubectl fijo, se puede hacer:

        kubectl config set-context --current --namespace=<namespace name>

    
### Pods

    Unidad más pequeña de trabajo en un cluster de kubernetes. Encapsula uno o más contenedores, pero lo normal es que sea uno. Básicamente todo el scheduling se basa en tener pods levantados y sanos. Los contenedores en un mismo pod comparten espacio de red y almacenaje.

    En Kubernetes, cada Pod tiene una IP privada única dentro del clúster. Por defecto no hay restricciones de comunicación entre Pods, por lo que es necesario usar NetworkPolicies (u otras capas) para implementar reglas de tipo firewall.

    Arrancamos un pod de prueba:

        kubectl create namespace nginx-prueba
        kubectl config set-context --current --namespace=nginx-prueba
        kubectl run mi-nginx --image=nginx
        kubectl get pod mi-nginx -o wide
        kubectl get pod mi-nginx -o yaml
        kubectl get pod --show-labels 
        kubectl run alpine --image=alpine/curl:8.17.0 --command sleep infinity
        kubectl exec -it alpine -- sh  

    Para agregar un tag:

        kubectl label

### Services

    Como ya sabemos, comunicarnos por IPs entre contenedores (o pods) es engorroso e inestable. Con los service logramos no solo funcionar como DNS si no que también actuan como balanceador de carga.

    Si tengo 5 pods de mi aplicacion apantallados por un service, este se encarga de distribuir las llamadas a los pods. La comunicación sigue viajando entre worker nodes gracias a kube-proxy (o equivalente instalado), pero ganamos la flexibilidad y abstraccion de poder llamar de un pod a otro simplemente por su nombre.

    Los services se asocian a pods por medio de etiquetas. En nuestro caso, al pod que arrancamos ha sido por el comando run, por lo que se le ha asignado una equita "run": "mi-nginx".

        kubectl expose pod mi-nginx --port=8000 --target-port=80 --type ClusterIP

    Los tipos de servicios básicos son:

        * ClusterIP: Servicios para aplicaciones internas sin salida al mundo exterior. 
        * NodePort: Abre un puerto en TODOS los nodos del cluster. Suele ser de 30000 a 32767 el rango permitido. Necesitas saber la IP de algún nodo o de un balanceador de carga que tengas frente a los nodos.
        * LoadBalancer: Es un tipo complejo y suele estar integrado con proveedores de la nube para configurar un balanceador de carga. Nuestro cluster local nos simula este comportamiento en localhost.

    Para crear un NodePort:

        kubectl expose pod mi-nginx --port=8000 --target-port=80 --type NodePort --name nginxnp

    Para crear un LoadBalancer:

        kubectl expose pod mi-nginx --port=8000 --target-port=80 --type LoadBalancer --name nginxlb

#### Operator Ingress

    La manera más limpia de exponer algo al mundo exterior es instalando un operador ingress. Un operador instala objetos nuevos de kubernetes y configuraciones para que estos funcionen.

    Un operador, simplificadamente, es un conjunto de PODS que tienen permisos especiales sobre el cluster y están subscritos a los eventos del API server (este comportamiento se conoce como Controllers). Al recibir eventos de cambios que les interese, ejecutan acciones sobre el cluster.

    Para listar los CRD (Custom Resource Definitions)
    
        kubectl get crds

    Vamos a instalar el Ingress:

        kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.11.2/deploy/static/provider/cloud/deploy.yaml

    El operador para el Ingress NO genera ningún CRD ya que usa objetos que existen en el cluster (ver yaml). Lo que hace este operador es crear un service del tipo LoadBalancer en dos puertos en los workers node y mapear puertos 80 y 443 a estos puertos de los worker nodes.

    Para hacer uso de este nuevo controlador, hay que crear un objeto ingress (Mirar carpeta de objetos en ejemplo).


### Volumenes

    Los Pods al final son contenedores que se están ejecutando en algún host, por lo que tampoco poseen persistencia en memoria, es decir, son efimeros. Hay servicios que requieren un respaldo en memoria física (las bases de datos, por ejemplo...).

    Tenemos la opción de tener una especia de bind mount para los pods. OJO, NO ES NADA RECOMENDABLE ESTA OPCIÓN, pero para una demo nos puede valer...

          volumeMounts:
            - name: host-volumes
              mountPath: /app/data

    Esta propiedad dentro del pod (dentro de la propiedad containers) indica en que punto estamos montando un volumen declarado con el nombre de "host-volumes". Para declar un volumen, tenemos que poner a la altura de containers esto:

  volumes:
    - name: host-volumes
      hostPath: 
        path: ./objetos-varios/hello (ESTA RUTA ES UN EJMPLO)

    De nuevo, esto NO SE DEBE HACER exepto para alguna prueba.

    Existe el concepto de PersistenVolume, y es un objeto abstracto que representa un lugar de almacenaje. Podemos crear este objeto abstracto pero que siga apuntando a rutas del host:

    apiVersion: v1
    kind: PersistentVolume
    metadata:
        name: local-pv
    spec:
        capacity:
            storage: 1Gi
    accessModes:
        - ReadWriteOnce
    hostPath:
        path: /mnt/data

    Y luego crear lo que se conoce como un PersitentVolumeClaim, que es ya cuando indicamos cuanto espacio queremos tener asignado y por el cual funcionaremos:

    apiVersion: v1
    kind: PersistentVolumeClaim
    metadata:
        name: local-pvc
    spec:
        accessModes:
            - ReadWriteOnce
        resources:
            requests:
            storage: 1Gi

    ¿Que ganamos? tenemos el mismo problema con el hostPath a pelo, pero ganamos una ligera capa de abstraccion a nivel de pod, ya que no hace falta repetir el punto de montaje en cada pod a una carpeta especifica del host. Esto es interesante por ejemplo para controllers de logs, que siempre tienen que mirar los logs que se dejan en cada nodo.

    Hay una capa más de abstracción que resuelve el problema de tener sincronizado carpetas en el host, y son los StorageAccounts. Son un objeto que configura una conexión con algún tipo de disco o proveedor en la nube. Cuando usamos esto, nos saltamos el objeto PV.

    En nuestros clusters, hay comportamientos que pueden resultarnos extraños con este tema de los volumenes.

### Secrets/configmaps

    Hay maneras dinámicas de inyectar configuraciones y variables de entornos. Se utiliza el objeto ConfigMap de kubernetes y luego se cargan en el pod que los necesiten.

    Para crear un configMap, podemos usar el YML:

        apiVersion: v1
        kind: ConfigMap
        metadata:
            name: game-demo
        data:
            player_initial_lives: "3"
            ui_properties_file_name: "user-interface.properties"

    O la linea de comandos:

    kubectl create configmap game-demo --from-literal=player_initial_lives="3" --from-literal=ui_properties_file_name="user-interface.properties"

    Para usarlos luego en el pod, podemos usar una propierdad del config:

    env:
        - name: INITIAL_LIVES 
          valueFrom:
            configMapKeyRef:
                name: game-demo
                key: player_initial_lives 

    O masivamente inyectando todo:

    envFrom:
      - configMapRef:
          name: game-demo

    O como un volumen:

    spec:
    containers:
    - name: mi-app
        image: nginx
        volumeMounts:
        - name: config-vol
        mountPath: /etc/config # Los archivos aparecerán aquí
    volumes:
    - name: config-vol
        configMap:
        name: game-demo

    Los ConfigMaps vienen bien para datos no sensibles. Para datos más sensibles se usan los secrets. Los valores de los secrets no suelen salir en los logs de despliegue y están codificados.

    Para crear un secret con certificados:

        kubectl create secret generic mis-certificados --from-file=tls.crt=cert.pem --from-file=tls.key=key.pem

    Para crear secrets normales:

        kubectl create secret generic mis-certificados --from-file=tls.crt=cert.pem --from-file=tls.key=key.pem

    Para usarlos luego en un POD:

    apiVersion: v1
    kind: Pod
    metadata:
    name: pod-seguro
    spec:
    containers:
    - name: nginx
        image: nginx
        volumeMounts:
            - name: vol-certificados
            mountPath: "/etc/nginx/ssl" 
            readOnly: true
    volumes:
    - name: vol-certificados
        secret:
        secretName: mis-certificados


### Registry externos.

    Para que nuestro cluster pueda llamar a repositorios privados, hay que configurar secretos en el namespace que estamos usando.

    kubectl create secret docker-registry mi-registry --docker-username=user --docker-password=password --docker-email=email --docker-server=string

    kubectl create secret docker-registry mi-registry --docker-username= --docker-password= --docker-email=joseagcv@gmail.com --docker-server=https://index.docker.io/v1/

    Luego en el pod hay que poner a la altura de containers:

    imagePullSecrets:
        - name: mi-registry

### ReplicaSets

    SOn objetos de kubernetes que nos permiten indicar cuantos pods queremos levantar. Se encarga de siempre tener esta cantidad de pods levantados y si alguno muere o no está saludable, se encarga de reiniciarlo/crear uno nuevo.

    La salud de los pods se monitorean por medio de las probes. Las probes se definen a nivel de contenedor (dentro del template del Pod). El ReplicaSet reacciona ante la muerte física del pod (Liveness), mientras que el Deployment y los Services usan la Readiness para saber si el pod puede recibir usuarios.

    Veamos en fichero un RS.

### Deployment

    Es un objeto de orden superior que gestiona los replicasets, ampliando su funcionalidad y agregando capacidades como las de despliegue en caliente, despliegue gradual y roll back de versiones.

    Veamos en fichero un deployment.

    Para hacer un cambio de version por ejemplo:

        kubectl set image deployment/mi-web-deploy nginx=nginx:1.22 
    
    Para verificar el proceso:

        kubectl rollout status deployment/mi-web-deploy

    Para hacer rollback:

        kubectl rollout undo deployment/mi-web-deploy

    Para listar las revisiones (versiones):

        kubectl rollout undo deployment/mi-web-deploy --to-revision=1

    Obviamente para esto hay que listar las revisiones:
        
        kubectl rollout history deployment/mi-web-deploy



