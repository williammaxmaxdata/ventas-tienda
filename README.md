# Informe diario de ventas

Cada noche, cada tienda envía por correo las ventas del día. n8n guarda el archivo en la carpeta `ventas` y este proyecto rehace el informe. Las tiendas y las cifras son ficticias.

- **Informe:** `informe/informe.md`, disponible después de la primera ejecución
- **Resumen con IA:** `informe/resumen.md`, si hay una clave configurada

## Añadir las ventas a mano

En la web de GitHub, entra en `ventas`, pulsa **Add file > Upload files** y sube el CSV. El nombre es `tienda_AAAA-MM-DD.csv`, y las columnas son `fecha,producto,unidades,precio_unidad`. El informe se actualiza solo.

## Probarlo en tu ordenador

```
pip install -r requirements.txt
python informe.py
```

## Activar el resumen con IA

En GitHub: **Settings > Secrets and variables > Actions > New repository secret**. Nombre: `ANTHROPIC_API_KEY`. Valor: tu clave. No la escribas nunca en un archivo.

Proyecto de la guía de GitHub