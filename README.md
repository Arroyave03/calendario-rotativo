# 📅 Calendario de Turnos Bancolombia

## Descripción

Aplicación web moderna para la gestión automatizada de horarios de un equipo de 15 personas con rotación inteligente de turnos. Diseñada específicamente para cumplir con las restricciones laborales y políticas de rotación de diferentes categorías de empleados.

## 🌟 Características Principales

- **Interfaz Moderna**: Diseño inspirado en la identidad visual de Bancolombia
- **Rotación Inteligente**: Algoritmo avanzado de equidad para turnos de viernes
- **Restricciones Laborales**: Cumple automáticamente con los límites de días laborales por categoría
- **Persistencia de Datos**: Historial completo de horarios y rotaciones
- **Interfaz Responsive**: Compatible con dispositivos móviles y de escritorio
- **Localización**: Interfaz completamente en español

## 👥 Estructura del Equipo

### Teleperformance (8 miembros)
- Frank, Miguel, Sebas, Aury, Salomon, Samuel, Clara, Camilo
- **Días laborales**: Máximo 3 días (incluyendo martes obligatorio)

### House Work (5 miembros)
- Gloria, Cris, Fredy, Sergio, Deysy
- **Días laborales**: Máximo 2 días (incluyendo martes obligatorio)

### Renting (2 miembros)
- Fer, Chechito
- **Días laborales**: Solo martes

## 📊 Restricciones de Capacidad Diaria

| Día | Capacidad | Descripción |
|-----|-----------|-------------|
| Lunes | 6 personas | Selección automática |
| Martes | 15 personas | **Todo el equipo (obligatorio)** |
| Miércoles | 5 personas | Selección automática |
| Jueves | 6 personas | Selección automática |
| Viernes | 4 personas | **Rotación inteligente** |

## 🤖 Algoritmo de Rotación de Viernes

### Características del Algoritmo Mejorado:

1. **Prioridad de Equidad**: Considera historial de 4 semanas para maximizar equidad
2. **Evita Consecutivos**: Previene asignaciones consecutivas cuando es posible
3. **Garantía de Llenado**: Siempre asigna exactamente 4 personas
4. **Flexibilidad Inteligente**: Permite consecutivos solo cuando es matemáticamente necesario

### Proceso de Selección:

```
1. Evaluar candidatos elegibles (13 personas - excluye Renting)
2. Calcular puntuaciones de equidad basadas en historial reciente
3. Priorizar candidatos sin trabajo consecutivo
4. Si no hay suficientes, seleccionar los más equitativos
5. Garantizar exactamente 4 personas asignadas
```

## 🚀 Instalación y Configuración

### Prerrequisitos

- Python 3.7+
- Flask
- Navegador web moderno

### Instalación

1. **Clonar el repositorio**:
   ```bash
   git clone https://github.com/tu-usuario/calendario-turnos-bancolombia.git
   cd calendario-turnos-bancolombia
   ```

2. **Instalar dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Ejecutar la aplicación**:
   ```bash
   python app.py
   ```

4. **Abrir en navegador**:
   ```
   http://localhost:5000
   ```

## 📁 Estructura del Proyecto

```
📦 calendario-turnos-bancolombia/
├── 📄 app.py                 # Aplicación principal Flask
├── 📁 templates/
│   └── 📄 index.html         # Interfaz de usuario
├── 📁 data/
│   ├── 📄 schedule_history.json    # Historial de horarios
│   ├── 📄 rotation_state.json      # Estado de rotación
│   └── 📄 README.md                # Documentación de datos
├── 📄 requirements.txt       # Dependencias Python
├── 📄 README.md             # Este archivo
└── 📁 .github/
    └── 📄 copilot-instructions.md   # Instrucciones para desarrollo
```

## 🎨 Diseño y Marca

La aplicación utiliza la identidad visual oficial de Bancolombia:

- **Colores Principales**: Azul Bancolombia (#003DA5), Amarillo (#FFDD00)
- **Tipografía**: Open Sans (sin serifa moderna)
- **Estilo**: Minimalista, profesional, accesible

## 📱 Funcionalidades de la Interfaz

### Panel Principal
- Visualización semanal del horario actual
- Indicadores visuales por categoría de empleado
- Navegación entre semanas

### Controles de Gestión
- **Generar Horario**: Crear nuevo horario semanal
- **Regenerar**: Crear nuevo horario para la semana actual
- **Ver Historial**: Revisar horarios y rotaciones anteriores
- **Reiniciar Rotación**: Resetear sistema de rotación de viernes

### Información del Sistema
- Estado actual de rotación
- Estadísticas de equidad
- Próximas rotaciones estimadas

## 🔧 API Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Página principal |
| POST | `/generate_schedule` | Generar nuevo horario |
| POST | `/regenerate_schedule` | Regenerar horario actual |
| GET | `/get_history` | Obtener historial completo |
| POST | `/reset_rotation` | Reiniciar rotación de viernes |
| POST | `/clear_all_data` | Limpiar todos los datos |

## 📊 Almacenamiento de Datos

### schedule_history.json
Almacena el historial completo de horarios generados:
```json
{
  "2024-01-08": {
    "monday": ["Frank", "Miguel", "Gloria", "Cris", "Fer", "Chechito"],
    "tuesday": ["Frank", "Miguel", ...],
    "wednesday": ["Sebas", "Aury", "Fredy", "Sergio", "Deysy"],
    "thursday": ["Salomon", "Samuel", "Clara", "Camilo", "Gloria", "Cris"],
    "friday": ["Frank", "Miguel", "Gloria", "Cris"]
  }
}
```

### rotation_state.json
Mantiene el estado de la rotación de viernes:
```json
{
  "rotation_list": ["Frank", "Miguel", "Sebas", ...],
  "current_index": 4,
  "history": [...],
  "last_updated": "2024-01-08T10:30:00"
}
```

## 🤝 Contribución

1. Fork el proyecto
2. Crear una rama para tu funcionalidad (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Añadir nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 📞 Soporte

Para soporte técnico o preguntas sobre el proyecto, por favor crear un issue en el repositorio de GitHub.

---

**Desarrollado con ❤️ para optimizar la gestión de horarios laborales**
