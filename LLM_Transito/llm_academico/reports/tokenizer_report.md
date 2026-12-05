# Informe del tokenizer

## train
- caracteres: 6,658,737; tokens: 1,356,817; caracteres/token: 4.91; desconocidos: 0
- reconstrucción: idéntica
- esenciales: {'á': True, 'é': True, 'í': True, 'ó': True, 'ú': True, 'ü': True, 'ñ': True, '¿': True, '¡': True, 'Artículo 131': True, 'Ley 769 de 2002': True, 'C-530 de 2003': True, 'RUNT': True, 'SOAT': True}
- 50 frecuentes: [('Ġde', 94145), (',', 61461), ('.', 52362), ('Ġla', 41004), ('Ġel', 27492), ('Ġy', 24882), ('Ġen', 23303), ('Ġdel', 16336), ('Ġque', 16170), ('Ġa', 15794), ('Ġlos', 15421), ('Ċ', 14540), ('Ġo', 13646), ('Ġlas', 12389), ('Ġse', 11958), ('Ġpor', 11706), ('Ġpara', 9643), ('Ġcon', 8790), ('Ġ', 8280), (':', 7680), ('Ġ(', 6836), ('ÂŃ', 6735), (')', 6417), ('-', 5926), ('Ġun', 5432), ('Ġal', 5167), ('2', 4400), ('ĠtrÃ¡nsito', 4357), ('Ġ2', 4342), ('ĠartÃŃculo', 4339), ('5', 4242), ('Ġno', 4178), ('Ġ1', 4045), ('1', 4021), ('Ġuna', 3993), ('Ġsu', 3725), ('Ġcm', 3637), ('ĠvehÃŃculo', 3601), ('Ġr', 3523), ('3', 3455), ('/', 3378), ('Ġlo', 3241), ('Ġ3', 3222), ('ĠvehÃŃculos', 2893), ('Ġcomo', 2800), ('[[', 2721), ('PAGE', 2721), (']]', 2721), ('Ġ5', 2657), ('4', 2633)]

## valid
- caracteres: 32,576; tokens: 6,960; caracteres/token: 4.68; desconocidos: 0
- reconstrucción: idéntica
- esenciales: {'á': True, 'é': True, 'í': True, 'ó': True, 'ú': True, 'ü': False, 'ñ': True, '¿': False, '¡': False, 'Artículo 131': True, 'Ley 769 de 2002': True, 'C-530 de 2003': False, 'RUNT': True, 'SOAT': False}
- 50 frecuentes: [('Ġde', 452), ('.', 424), ('Ċ', 274), ('Ġla', 201), (',', 192), ('Ġ', 144), ('Ġel', 121), ('Ġy', 119), ('Ġen', 97), ('Ġa', 74), ('Ġ(', 71), ('Ġlos', 66), ('Ġo', 66), (')', 64), ('Ġdel', 61), ('Ġque', 59), ('1', 59), ('3', 57), ('Ġpor', 56), (':', 52), ('Ġse', 52), ('Ġpara', 50), ('Ġlas', 49), ('2', 48), ('Â°.', 42), ('<|endoftext|>', 39), ('ArtÃŃculo', 38), ('ĠconducciÃ³n', 33), ('4', 30), ('Ġun', 29), ('ParÃ¡grafo', 27), ('ĠartÃŃculo', 26), ('ĠTransporte', 26), ('Ġno', 22), ('ĠtrÃ¡nsito', 22), ('ĠvehÃŃculo', 20), ('Ġlicencia', 20), ('ĠSistemas', 20), ('Ġ1', 19), ('Ġbajo', 19), ('ados', 19), ('ĠLos', 18), ('ĠvehÃŃculos', 18), ('Ġcon', 18), ('Ġalcohol', 17), ('Ġ2', 17), ('Ġinflujo', 16), ('Ġpsicoactivas', 16), ('ĠLey', 16), ('ar', 16)]

## test
- caracteres: 140,817; tokens: 26,885; caracteres/token: 5.24; desconocidos: 0
- reconstrucción: idéntica
- esenciales: {'á': True, 'é': True, 'í': True, 'ó': True, 'ú': True, 'ü': True, 'ñ': True, '¿': True, '¡': False, 'Artículo 131': False, 'Ley 769 de 2002': True, 'C-530 de 2003': False, 'RUNT': True, 'SOAT': True}
- 50 frecuentes: [('Ġde', 2035), ('.', 1047), (',', 951), ('Ġla', 898), ('Ċ', 857), ('Ġy', 643), ('Ġel', 635), ('Ġ', 485), ('Ġlos', 439), ('Ġdel', 427), ('Ġen', 419), ('Ġque', 375), ('Ġlas', 338), ('Ġa', 314), ('Ġse', 253), ('Ġcon', 240), ('Ġpor', 208), ('ĠTransporte', 205), ('Ġpara', 196), ('Ġo', 178), ('Ġservicio', 165), ('Ġtransporte', 140), ('Ġempresa', 120), (':', 118), ('ĠvehÃŃculos', 118), ('<|endoftext|>', 109), ('Ġal', 100), ('ArtÃŃculo', 98), ('Ġun', 91), ('Ġsu', 81), ('ĠMinisterio', 81), ('ĠServicio', 80), ('ĠvehÃŃculo', 80), ('ĠPÃºblico', 79), ('ĠEspecial', 79), ('Ġno', 78), ('ĠTerrestre', 78), ('ĠAutomotor', 78), ('Ġlo', 77), (')', 76), ('Ġ(', 75), ('Ġpresente', 70), ('Ġempresas', 70), ('ĠprestaciÃ³n', 67), ('ĠoperaciÃ³n', 63), ('ĠdeberÃ¡', 61), ('-', 60), ('Ġuna', 58), ('Ġdecreto', 57), ('Ġcapacidad', 52)]
