# Análisis de Medidas de Seguridad y Compromisos - BiblioLand

## Medidas de Seguridad Implementadas

### 1. Autenticación y Autorización (Flask-Login + Bcrypt)

**Justificación:**

- **Problema original:** Cualquier persona con acceso a la URL podía crear/eliminar libros y usuarios sin restricciones.
- **Solución:** Sistema de login con roles (admin/librarian) y protección de rutas con `@login_required`.
- **Tecnología:** Flask-Login para sesiones + Bcrypt para hashing de contraseñas.

**Implementación:**

- Modelo `AdminUser` con contraseñas hasheadas (nunca en texto plano)
- Sesiones con cookies HTTP-only y SameSite=Lax
- Decorador `@login_required` en todas las rutas CRUD
- Control de roles: solo admins pueden eliminar usuarios

**Compromisos:**

- ⚖️ **UX vs Seguridad:** Los usuarios deben autenticarse antes de cada sesión (timeout 30min), lo que añade fricción pero es necesario.
- ⚖️ **Rendimiento:** El hashing de contraseñas con bcrypt (12 rounds) añade ~200ms por login, pero es imperceptible para el usuario final.
- ⚖️ **Complejidad:** Se añade una tabla `admin_users` y lógica de roles, aumentando la complejidad del sistema pero ganando trazabilidad (auditoría de quién hace qué).

---

### 2. Protección CSRF (Flask-WTF)

**Justificación:**

- **Problema original:** Un atacante podía crear un sitio malicioso con un formulario que enviara POST a `/books/delete/1` y, si el administrador estaba logueado, se ejecutaría la acción.
- **Solución:** Tokens CSRF únicos por sesión que se validan en cada POST.
- **Tecnología:** Flask-WTF CSRFProtect con tokens en hidden inputs.

**Implementación:**

- Token CSRF incluido en todos los formularios: `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`
- Validación automática antes de procesar cualquier POST/PUT/DELETE
- Cookie SameSite=Lax como capa adicional de protección

**Compromisos:**

- ⚖️ **Desarrollo:** Se debe añadir `{{ csrf_token() }}` en cada formulario; omitirlo genera error 400. Automatizable con WTForms pero añade boilerplate.
- ⚖️ **APIs REST:** CSRF no aplica a APIs JSON sin estado (stateless); para APIs futuras se recomienda JWT en lugar de sesiones cookie-based.
- ⚖️ **Testing:** Los tests deben incluir tokens CSRF válidos, complicando ligeramente las pruebas automatizadas.

---

### 3. Rate Limiting (Flask-Limiter)

**Justificación:**

- **Problema original:** Sin límites, un atacante podía:
  - Intentar miles de logins por segundo (brute force)
  - Crear miles de libros/usuarios saturando la BD
  - Realizar DDoS básico contra el servidor
- **Solución:** Límites configurables por IP y por endpoint.
- **Tecnología:** Flask-Limiter con storage en memoria (Redis en producción).

**Implementación:**

- Límites globales: 200 peticiones/día, 50/hora por IP
- Login: 5 intentos/minuto (anti-brute force)
- CRUD libros/usuarios: 10-20 peticiones/minuto
- Respuesta HTTP 429 (Too Many Requests) al exceder límites

**Compromisos:**

- ⚖️ **Usuarios legítimos bloqueados:** Si varios usuarios comparten IP (NAT corporativo), pueden alcanzar el límite conjuntamente. Solución: aumentar límites o usar autenticación basada en usuario en lugar de IP.
- ⚖️ **Escalabilidad:** Storage en memoria no escala horizontalmente; en producción se requiere Redis/Memcached, añadiendo infraestructura.
- ⚖️ **Falsos positivos:** Scrapers legítimos o integraciones pueden disparar límites; se requiere whitelist de IPs confiables.

---

## Tabla Comparativa de Compromisos

| Medida                  | Beneficio de Seguridad             | Compromiso Aceptado                | Mitigación                                         |
| ----------------------- | ---------------------------------- | ---------------------------------- | -------------------------------------------------- |
| **Autenticación**       | Acceso controlado, trazabilidad    | Fricción de login cada 30min       | Implementar "Recordarme" con tokens seguros        |
| **CSRF**                | Previene ataques cross-site        | Boilerplate en formularios         | Usar WTForms para automatizar tokens               |
| **Rate Limiting**       | Protección DDoS y brute force      | Posibles bloqueos legítimos en NAT | Whitelist de IPs + límites basados en usuario      |
| **Bcrypt**              | Contraseñas imposibles de revertir | ~200ms por login                   | Imperceptible; ajustar "cost" si es problema       |
| **SQL Injection (ORM)** | Queries parametrizadas seguras     | Limitaciones del ORM vs SQL raw    | Aceptable; queries complejas vía stored procedures |

---

## Requisitos de la Tarea 2 Mantenidos

### Requisitos Funcionales (sin cambios)

- ✅ CRUD de libros y usuarios
- ✅ Sistema de préstamo/devolución con validaciones
- ✅ Patrones de diseño (Facade, Observer, Factory)

### Requisitos No Funcionales (impactados y mejorados)

- ✅ **Disponibilidad:** Rate limiting previene caídas por DDoS
- ✅ **Integridad:** CSRF y autenticación previenen modificaciones no autorizadas
- ⚠️ **Rendimiento:** Ligera sobrecarga por validaciones de seguridad (<5% de latencia)
- ✅ **Usabilidad:** Login añade un paso pero mejora confianza del usuario

---

## Métricas de Seguridad

| Vulnerabilidad                        | Antes                         | Después                             |
| ------------------------------------- | ----------------------------- | ----------------------------------- |
| OWASP A01 (Broken Access Control)     | 🔴 Crítico                    | 🟢 Mitigado con @login_required     |
| OWASP A02 (Cryptographic Failures)    | 🔴 Contraseñas en texto plano | 🟢 Bcrypt con salt                  |
| OWASP A03 (Injection)                 | 🟡 Bajo (ORM protege)         | 🟢 Confirmado con ORM parametrizado |
| OWASP A04 (Insecure Design)           | 🔴 Sin rate limiting          | 🟢 Límites por IP/endpoint          |
| OWASP A05 (Security Misconfiguration) | 🟡 SECRET_KEY débil           | 🟢 32 bytes aleatorios              |
| CSRF                                  | 🔴 Vulnerable                 | 🟢 Protegido con tokens             |

---

## Recomendaciones para Producción

1. **HTTPS obligatorio:** `SESSION_COOKIE_SECURE = True` requiere SSL/TLS
2. **Redis para rate limiter:** Reemplazar `memory://` por Redis distribuido
3. **Logging de auditoría:** Registrar todos los logins y operaciones críticas
4. **2FA opcional:** Añadir autenticación de dos factores para admins
5. **Content Security Policy (CSP):** Headers HTTP para prevenir XSS
6. **Actualización de dependencias:** `pip-audit` mensual para detectar CVEs

---

## Conclusión

Las tres medidas implementadas cubren las principales vulnerabilidades de aplicaciones web (OWASP Top 10). Los compromisos son aceptables para un sistema de biblioteca académica, donde la seguridad prima sobre la velocidad de acceso. El impacto en UX es mínimo (un login cada 30min) y el beneficio en confiabilidad y protección de datos es sustancial.
