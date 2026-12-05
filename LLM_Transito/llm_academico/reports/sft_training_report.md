# Informe de entrenamiento SFT propio

- Modelo: Transformer decoder-only propio de aproximadamente 13M parámetros.
- Checkpoint base: `pretrain_13m/step_001000`.
- Datos: 380 train y 60 valid; test separado de 40 ejemplos.
- Épocas: 3; pasos finales: 285.
- Mejor valid_loss: 1.548920, época 3.
- Limitación: por tamaño y datos limitados, las respuestas generadas pueden ser repetitivas, incompletas o jurídicamente erróneas; no es asesoría legal.
