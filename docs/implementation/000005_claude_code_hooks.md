# Implementación: Hooks de Claude Code

**ID:** 000005  
**Plan relacionado:** [000001_reminders_app_plan.md](../plan/000001_reminders_app_plan.md)  
**Fecha:** 2025-12-05  
**Estado:** Completado

---

## Objetivo

Configurar hooks de Claude Code para prevenir operaciones peligrosas como el borrado accidental de carpetas durante el desarrollo.

---

## Documentación de Referencia

- [Claude Code Hooks Guide](https://code.claude.com/docs/en/hooks-guide)
- [Hooks Reference](https://docs.claude.com/en/docs/claude-code/hooks)

---

## Conceptos Clave

### ¿Qué son los Hooks?

Los hooks son comandos de shell definidos por el usuario que se ejecutan en diferentes puntos del ciclo de vida de Claude Code. Proporcionan control determinístico sobre el comportamiento de Claude.

### Tipos de Hooks

| Hook | Descripción |
|------|-------------|
| `PreToolUse` | Se ejecuta antes de una llamada a herramienta. Puede bloquear la operación. |
| `PostToolUse` | Se ejecuta después de una llamada a herramienta. |
| `Notification` | Se ejecuta cuando hay notificaciones. |
| `Stop` | Se ejecuta cuando Claude termina de procesar. |

### Exit Codes

| Código | Efecto |
|--------|--------|
| 0 | Permitir la operación |
| 2 | Bloquear la operación (Claude no ve que fue bloqueada) |

---

## Implementación

### Archivo: `~/.claude/hooks/prevent_delete.py`

```python
#!/usr/bin/env python3
"""
Claude Code Hook: Prevent Directory Deletion

Bloquea comandos que intentan borrar directorios:
- rm -r, rm -rf, rm -fr
- rmdir
- find con -delete en directorios
"""

import json
import sys
import re


def is_directory_deletion(command: str) -> tuple[bool, str]:
    """Check if a command attempts to delete directories."""
    command = command.strip()
    
    dangerous_patterns = [
        (r'\brm\s+(-[a-zA-Z]*r[a-zA-Z]*|-[a-zA-Z]*f[a-zA-Z]*r[a-zA-Z]*)\s+', 
         "rm with recursive flag"),
        (r'\brmdir\s+', "rmdir command"),
        (r'\bfind\s+.*-type\s+d.*-delete', "find with directory deletion"),
        (r'\brm\s+-rf\s+/', "rm -rf on root path"),
        (r'\brm\s+-rf\s+\*', "rm -rf with wildcard"),
    ]
    
    for pattern, reason in dangerous_patterns:
        if re.search(pattern, command, re.IGNORECASE):
            return True, reason
    
    return False, ""


def main():
    try:
        input_data = json.load(sys.stdin)
        tool_input = input_data.get("tool_input", {})
        command = tool_input.get("command", "")
        
        if not command:
            sys.exit(0)
        
        is_blocked, reason = is_directory_deletion(command)
        
        if is_blocked:
            print(f"BLOCKED: {reason} - {command}", file=sys.stderr)
            sys.exit(2)
        
        sys.exit(0)
        
    except Exception:
        sys.exit(0)


if __name__ == "__main__":
    main()
```

### Configuración: `~/.claude/settings.json`

```json
{
  "alwaysThinkingEnabled": false,
  "gitAttribution": false,
  "includeCoAuthoredBy": false,
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 ~/.claude/hooks/prevent_delete.py"
          }
        ]
      }
    ]
  }
}
```

---

## Checklist de Implementación

- [x] Crear directorio `~/.claude/hooks/`
- [x] Crear script `prevent_delete.py`
- [x] Hacer ejecutable el script (`chmod +x`)
- [x] Actualizar `~/.claude/settings.json` con configuración de hooks
- [x] Verificar JSON válido

---

## Comandos Ejecutados

```bash
# Crear directorio de hooks
mkdir -p ~/.claude/hooks

# Crear script Python
cat > ~/.claude/hooks/prevent_delete.py << 'PYEOF'
# ... contenido del script ...
PYEOF

# Hacer ejecutable
chmod +x ~/.claude/hooks/prevent_delete.py

# Actualizar settings
echo '{"alwaysThinkingEnabled":false,...}' > ~/.claude/settings.json
```

---

## Archivos Creados/Modificados

| Archivo | Descripción | Ubicación |
|---------|-------------|-----------|
| `prevent_delete.py` | Hook para prevenir borrado de carpetas | `~/.claude/hooks/` |
| `settings.json` | Configuración de Claude Code | `~/.claude/` |

---

## Notas

- El hook usa `exit(2)` para bloquear operaciones silenciosamente
- En caso de error en el script, permite la operación por defecto (fail open)
- El matcher `"Bash"` aplica solo a comandos de terminal

---

## Resultado

**Estado final:** Completado  
**Siguiente paso:** Configurar Docker y PostgreSQL
