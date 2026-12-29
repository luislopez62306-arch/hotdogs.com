# Producción 3D y dirección de arte

Úsalo cuando el cliente pida nivel de agencia, "que no parezca de IA" o publicidad conceptual, y cuando ya rechazó capturas planas o composiciones de plantilla.

## Rechazos confirmados por el usuario
| Qué se entregó | Qué dijo |
|---|---|
| Sobre dibujado en vector con título arriba | Que se hicieran nuevos y que no parecieran de IA |
| Capturas de pantalla con cinta y notas a mano, sobre crema o vino | «No me gustan, sé que los puedes hacer mejor» |
| Tres opciones: anillo en óvalo, cita tipográfica, objeto recortado | No eligió ninguna; pidió una evolución profunda, no ajustes |

## Lo que pidió evitar
Plantillas repetidas, foto con frase encima como única solución, teléfonos flotando sin intención, moños y notificaciones en exceso, fondos artificiales, sombras falsas, texto chico, minimalismo vacío, collage desordenado y piezas que podrían ser de cualquier negocio.

## Lo que pidió
Variedad artística con identidad reconocible, idea que se entienda antes de leer, públicos distintos (no todo nupcial), español mexicano natural y calidad antes que cantidad. No anotes aquí una preferencia hasta que el usuario la confirme.

**Diseños aprobados: ninguno todavía.** Las piezas 3D del piloto esperan su revisión.

## Método
1. Escribe la idea como objeto + giro. Si necesita explicación, cámbiala.
2. Boceta tres caminos. Descarta los que repiten recursos de entregas anteriores.
3. Prueba el elegido a 45 % y 24 muestras (10 a 20 s). Corrige forma y luz ahí.
4. Render final a 150 % y 64 muestras con OpenImageDenoise. En CPU de 4 núcleos: 4 a 8 min; el tul tarda más. Deja la cola en segundo plano.
5. Texto siempre vivo, encima del render, nunca horneado, salvo cuando es parte de la escena.
6. Mira cada pieza a tamaño real.

## Herramientas
`pip install bpy pillow numpy scipy fonttools` en un entorno aparte. Pon `ESTUDIO=/ruta/` con carpetas `f/` (fuentes ttf), `lib/`, `tx/`, `r/` y `blend/`.
- `scripts/blender/kit.py`: escena, luces, papel, lacre con relieve, tarjetas, teléfono, texto 3D.
- `cake.py`: pasteles con betún de manga. `puff.py`: letras infladas y capitoneadas. `modkit.py`: modelos CC0, listones, telas a sangre.
- `ph.py`: descarga modelos, texturas y luces CC0 de Poly Haven.
- Arte de dominio público: API del Art Institute of Chicago (`query[term][is_public_domain]=true`).

## Errores que ya costaron tiempo
- La vista AgX apaga los colores planos. Para sets pop usa `Khronos PBR Neutral`.
- Una tela con textura muy grande parece plástico: repite la textura y varía los pliegues.
- Pliegues paralelos e iguales se ven generados: modula su fuerza por zonas.
- Algunos modelos CC0 traen marcas en la textura. Tápalas con una etiqueta de la escena.
- Una captura de pantalla debe terminar justo donde termina la sección; una franja de la siguiente delata el montaje.
- `mask-image` con archivos locales no carga en Chromium: incrusta el logo como data URI.
