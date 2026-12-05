# SFT práctico v2 — resultado verificable

## Propósito

Versión enfocada en situaciones cotidianas de tránsito en Colombia: siniestros, fuga, choque con daños materiales, pérdida de documentos, SOAT, comparendos/fotodetección y trámites de vehículo.

## Datos y controles

- 240 ejemplos prácticos con una fuente institucional registrada por ejemplo.
- División aislada: 192 entrenamiento, 24 validación y 24 prueba.
- Las respuestas omiten montos, plazos y decisiones de responsabilidad que dependen del caso o de norma vigente.
- La interfaz usa recuperación por intención de las guías verificadas y presenta el enlace de la fuente; no expone generación libre cuando no encuentra guía respaldada.

## Entrenamiento

- Inicio: `checkpoints/pretrain_13m/step_001000`.
- Hardware: CUDA (GPU NVIDIA disponible).
- 6 épocas, 288 pasos globales, AdamW, `lr=3e-5`, lote 4 y acumulación 2.
- Mejor checkpoint por pérdida de validación: `checkpoints/sft_practical_v2/best` (época 6).

| Métrica | Resultado |
|---|---:|
| Train loss final | 3.7253 |
| Valid loss final | 3.4648 |
| Valid perplexity final | 31.9704 |
| Test loss (una sola evaluación) | 3.5304 |
| Test perplexity | 34.1368 |

La pérdida de validación disminuyó en las seis épocas; en este piloto no se observa una señal de sobreajuste por esa métrica. Esto no certifica exactitud jurídica: cada respuesta debe verificarse en la fuente enlazada.
