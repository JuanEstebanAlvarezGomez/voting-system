# Sistema de Votaciones

---

## Requisitos previos

-Python 3.9 o superior

-PostgreSQL

-Git

---

## Instrucciones para ejecutar localmente 

1. Clonar el repositorio en la ruta deseada (CMD o PowerShell)
- git clone https://github.com/JuanEstebanAlvarezGomez/voting-system.git
- cd voting-system

2. Crear el entorno local
- python -m venv venv
- venv\Scripts\activate

3. Instalar las dependencias
- python.exe -m pip install --upgrade pip setuptools wheel
- pip install -r requirements.txt

4. Configurar las variables de entorno:

4.1. (Copiar el archivo de ejemplo .env) copy .env.example .env

4.2. (abrir .env en un editor de texto y editar):

- ### DATABASE_URL=postgresql://usuario:contraseña@localhost:5432/voting_db

- ### Configuración JWT (deja los valores por defecto o cambia la clave secreta):
- SECRET_KEY=mi_clave_secreta_123456
- ALGORITHM=HS256
- ACCESS_TOKEN_EXPIRE_MINUTES=30

4.3. Guardar el archivo

5. Preparar la base de datos

Crea la base de datos **voting_db** a traves de Git bash o CMD

- psql -U postgres -c "CREATE DATABASE voting_db;"

6. Iniciar el servidor

Ejecutar dentro de la carpeta del proyecto

- uvicorn app.main:app --reload

7. Verificar

- Abrir el navegador y pegar: http://localhost:8000/docs
- En Swagger, haz clic en el botón "Authorize"
- En el formulario que aparece, introduce:
- **username**: admin
- **password**: admin123
- El resto de campos se dejan vacíos o con los valores por defecto

8. Prueba los endpoints

---

## Ejemplos de uso del API en cURL (o usa Swagger para validar)

1. Obten el token de acceso (CMD)

- curl -X POST "http://localhost:8000/token" -H "Content-Type: application/x-www-form-urlencoded" -d "username=admin&password=admin123"

2. Guardar el access_token para reemplazarlo en los demas cURL (Reemplazar en (TOKEN))

### Registrar un votante

- curl -X POST "http://localhost:8000/voters" -H "Authorization: Bearer (TOKEN)" -H "Content-Type: application/json" -d "{\"name\": \"María López\", \"email\": \"maria@example.com\"}"

### Registrar un candidato

- curl -X POST "http://localhost:8000/candidates" -H "Authorization: Bearer (TOKEN)" -H "Content-Type: application/json" -d "{\"name\": \"Carlos Ramírez\", \"party\": \"Partido Verde\", \"email\": \"carlos@example.com\"}"

### Emitir un voto

-  curl -X POST "http://localhost:8000/votes" -H "Authorization: Bearer (TOKEN)" -H "Content-Type: application/json" -d "{\"voter_id\": 1, \"candidate_id\": 1}"

### Obtener estadísticas

- curl -X GET "http://localhost:8000/votes/statistics" -H "Authorization: Bearer (TOKEN)"

### Descargar la gráfica de votos

- curl -X GET "http://localhost:8000/votes/chart" -H "Authorization: Bearer (TOKEN)" --output grafica.png

---

## Capturas de pantalla

### Obtención del token JWT
![Token](images/token.png)

### Registro de un votante
![Registro votante](images/votante.png)

### Registro de un candidato
![Registro candidato](images/candidato.png)

### Emisión de un voto
![Emisión voto](images/voto.png)

### Estadísticas de la votación
![Estadísticas](images/estadisticas.png)

### Gráfica de votos
![Gráfica de votos](images/graficacURL.png)

### Gráfica de votos generada con pandas y matplotlib
![Gráfica de votos](images/grafica.png)


