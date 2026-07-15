---
name: user-stories-generation
description: User Stories Generation. Use when la tarea trate de user, stories, generation, Conversión de requisitos a historias.
compatibility: Designed for GitHub Copilot Agent Mode
version: 3.0.0
category: requirements
priority: 3
triggers:
- '>-'
- Conversión de requisitos a historias
- Creación de backlog
- Documentación ágil
- generation
- Refinamiento de épicas
- stories
- user
- user stories generation
metadata:
  source: nttdata-pe-team-ai/.github-private
applicable_roles:
- analysis
applicable_targets:
- requirements
---

# User Stories Generation

## Cuándo usar este skill
- Conversión de requisitos a historias
- Creación de backlog
- Refinamiento de épicas
- Documentación ágil

## Formato Estándar

### Historia de Usuario

```markdown
## US-[ID]: [Título descriptivo]

**Como** [tipo de usuario]
**Quiero** [objetivo/acción]
**Para** [beneficio/valor]

### Descripción
[Contexto adicional y detalles]

### Criterios de Aceptación
- [ ] AC-1: [Criterio 1]
- [ ] AC-2: [Criterio 2]
- [ ] AC-3: [Criterio 3]

### Notas Técnicas
[Consideraciones de implementación]

### Dependencias
- [US-XXX] - [Descripción breve]

### Estimación
- **Story Points:** [1|2|3|5|8|13]
- **Complejidad:** [Baja|Media|Alta]
```

## Criterios de Aceptación (Given-When-Then)

### Formato BDD

```gherkin
Scenario: [Nombre del escenario]
 Given [precondición/contexto]
 And [precondición adicional]
 When [acción del usuario]
 And [acción adicional]
 Then [resultado esperado]
 And [resultado adicional]
```

### Ejemplo Completo

```gherkin
Scenario: Usuario inicia sesión exitosamente
 Given un usuario registrado con email "user@example.com"
 And el usuario no está bloqueado
 When ingresa sus credenciales correctas
 And hace clic en "Iniciar Sesión"
 Then debe ver el dashboard principal
 And debe mostrar mensaje de bienvenida
 And el sistema debe registrar el login en auditoría
```

## Validación INVEST

Cada historia debe cumplir:

| Criterio | Descripción | Validación |
|----------|-------------|------------|
| **I**ndependent | Puede completarse sin otras historias | ✅/❌ |
| **N**egotiable | Detalles negociables, no contrato | ✅/❌ |
| **V**aluable | Entrega valor al usuario/negocio | ✅/❌ |
| **E**stimable | Equipo puede estimar esfuerzo | ✅/❌ |
| **S**mall | Completable en un sprint | ✅/❌ |
| **T**estable | Criterios verificables | ✅/❌ |

## Proceso de Generación

### Paso 1: Identificar Actor
```markdown
Preguntas:
- ¿Quién usará esta funcionalidad?
- ¿Qué rol tiene en el sistema?
- ¿Hay diferentes tipos de usuarios?
```

### Paso 2: Definir Objetivo
```markdown
Preguntas:
- ¿Qué quiere lograr el usuario?
- ¿Cuál es la acción principal?
- ¿Hay sub-objetivos?
```

### Paso 3: Establecer Valor
```markdown
Preguntas:
- ¿Por qué es importante?
- ¿Qué problema resuelve?
- ¿Qué beneficio aporta?
```

### Paso 4: Escribir Criterios de Aceptación
```markdown
Para cada criterio:
- ¿Cuál es la precondición?
- ¿Qué acción dispara el comportamiento?
- ¿Qué resultado se espera?
```

### Paso 5: Validar INVEST
```markdown
Checklist:
- [ ] Independiente de otras historias
- [ ] Flexible en implementación
- [ ] Entrega valor claro
- [ ] Estimable por el equipo
- [ ] Cabe en un sprint
- [ ] Se puede probar
```

## Patrones Comunes

### CRUD Operations
```markdown
## US-XXX: Crear [Entidad]
Como [usuario]
Quiero crear un/una [entidad]
Para [beneficio]

## US-XXX: Ver [Entidades]
Como [usuario]
Quiero ver la lista de [entidades]
Para [beneficio]

## US-XXX: Editar [Entidad]
Como [usuario]
Quiero modificar un/una [entidad]
Para [beneficio]

## US-XXX: Eliminar [Entidad]
Como [usuario]
Quiero eliminar un/una [entidad]
Para [beneficio]
```

### Autenticación
```markdown
## US-XXX: Registro de Usuario
## US-XXX: Inicio de Sesión
## US-XXX: Recuperar Contraseña
## US-XXX: Cerrar Sesión
## US-XXX: Cambiar Contraseña
```

## Estimación de Story Points

### Escala Fibonacci
| Points | Complejidad | Tiempo aprox | Incertidumbre |
|--------|-------------|--------------|---------------|
| 1 | Trivial | Horas | Muy baja |
| 2 | Simple | 1 día | Baja |
| 3 | Moderada | 2-3 días | Baja |
| 5 | Compleja | 3-5 días | Media |
| 8 | Muy compleja | 1 semana | Alta |
| 13 | Épica (dividir) | >1 semana | Muy alta |

## Output Esperado

```markdown
## User Stories Generated

### Epic: [Nombre de la Épica]

#### US-001: [Título]
**Como** administrador
**Quiero** crear usuarios
**Para** gestionar accesos al sistema

**Criterios de Aceptación:**
```gherkin
Scenario: Crear usuario con datos válidos
 Given el admin está en la página de usuarios
 When completa el formulario con datos válidos
 And hace clic en "Crear"
 Then el usuario debe aparecer en la lista
 And debe recibir email de bienvenida
```

**Validación INVEST:** ✅✅✅✅✅✅
**Story Points:** 3
**Dependencias:** Ninguna

---
[Más historias...]

### Resumen del Backlog
| Épica | Historias | Total Points |
|-------|-----------|--------------|
| Auth | 5 | 13 |
| Users | 8 | 21 |
| Orders | 12 | 34 |
```

## Herramientas
- `read_file` - Leer requisitos existentes
- `create_file` - Crear archivos de historias
- `sequential-thinking` - Estructurar análisis

## Troubleshooting

| Problema | Causa probable | Acción recomendada |
| --- | --- | --- |
| El skill no se activa | La solicitud no contiene señales suficientes del dominio | Incluir términos como user, stories, generation, Conversión de requisitos a historias y aportar más contexto del objetivo o stack |
| La respuesta usando User Stories Generation queda superficial | Faltan archivos, restricciones o escenario concreto | Añadir rutas, entradas, criterios de éxito y volver a ejecutar el workflow principal |
| La guía no encaja del todo con el caso | Se está usando un skill demasiado genérico o demasiado específico | Combinar con skills relacionados o cambiar al skill que mejor represente el problema real |
