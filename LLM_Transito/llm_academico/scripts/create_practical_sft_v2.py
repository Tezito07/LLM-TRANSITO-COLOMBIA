"""Construye ejemplos SFT prácticos y trazables; no altera el dataset anterior."""
from __future__ import annotations

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "sft_v2"
SYSTEM = (
    "Eres un tutor educativo de tránsito terrestre vial para conductores particulares "
    "en Colombia. Responde en español colombiano, con pasos concretos y prudentes. "
    "No inventes normas, montos, plazos ni decisiones sobre culpabilidad. Si hay peligro "
    "o lesiones, prioriza pedir ayuda de emergencia. No reemplazas autoridades, abogados, "
    "aseguradoras ni personal médico."
)
SOURCES = {
    "siniestro": {"entidad": "Ministerio de Transporte", "norma_o_documento": "Orientación institucional sobre siniestros viales", "articulo_o_seccion": "Cómo ayudar en un siniestro vial", "url": "https://mintransporte.gov.co/publicaciones/7566/gobierno-nacional-implementara-atencion-integral-a-victimas-en-siniestros-viales/", "fecha_consulta": "2026-10-19"},
    "choque": {"entidad": "Ministerio de Transporte", "norma_o_documento": "Circular sobre choques simples", "articulo_o_seccion": "Daños materiales sin lesionados", "url": "https://mintransporte.gov.co/publicaciones/11167/ministerio-de-transporte-expidio-una-nueva-circular-para-resolver-choques-simples-en-las-vias-del-pais/", "fecha_consulta": "2026-10-19"},
    "licencia": {"entidad": "Ministerio de Transporte", "norma_o_documento": "Preguntas frecuentes: licencia de conducción", "articulo_o_seccion": "Duplicado por pérdida, hurto o deterioro", "url": "https://mintransporte.gov.co/preguntas-frecuentes/buscar/?q=licencia+de+conducci%C3%B3n", "fecha_consulta": "2026-10-19"},
    "tramite": {"entidad": "Ministerio de Transporte", "norma_o_documento": "Preguntas frecuentes: tránsito y trámites", "articulo_o_seccion": "Duplicado de licencia de tránsito", "url": "https://mintransporte.gov.co/preguntas-frecuentes/111/transito-tramites/", "fecha_consulta": "2026-10-19"},
    "soat": {"entidad": "Superintendencia Financiera de Colombia", "norma_o_documento": "SOAT", "articulo_o_seccion": "Cobertura y consulta", "url": "https://www.superfinanciera.gov.co/publicaciones/10114908/soat/", "fecha_consulta": "2026-10-19"},
    "runt": {"entidad": "RUNT", "norma_o_documento": "Resolución Única Compilatoria en materia de Tránsito", "articulo_o_seccion": "Verificación de SOAT en RUNT", "url": "https://www.runt.gov.co/sites/default/files/normas/MinTransporte-Resolucion-2022-N0045295_20220804.pdf", "fecha_consulta": "2026-10-19"},
    "simit": {"entidad": "SIMIT", "norma_o_documento": "Consulta ciudadana de multas y sanciones", "articulo_o_seccion": "Consulta de obligaciones", "url": "https://www.simit.org.co/", "fecha_consulta": "2026-10-19"},
}

CARDS = [
 ("siniestro_con_lesionados", "siniestro", ["me atropellaron y el conductor huyó", "vi que un carro atropelló a una persona y siguió", "tuve un siniestro vial con una persona lesionada"], "Primero protege tu vida y pide atención de emergencia; en ciudad puedes llamar al 123 y en carretera al #767. Evita exponerte al tráfico, señaliza solo si es seguro y no manipules a la persona lesionada salvo que haya un peligro inmediato o te guíe personal capacitado. Conserva, si puedes hacerlo sin riesgo, datos observables como placa, lugar, hora, dirección de huida y contactos de testigos. Da esa información a las autoridades y busca atención médica. No puedo determinar responsabilidades ni sustituir una denuncia o valoración médica."),
 ("choque_solo_danos", "choque", ["choqué otro carro y no hay heridos", "tuve un choque leve solo con daños", "me estrellé y nadie está lesionado"], "Confirma primero que realmente no haya personas lesionadas y toma medidas para evitar otro siniestro. En choques con solo daños materiales, reúne evidencia útil —fotos, ubicación, placas y datos de contacto— y, cuando sea seguro, retira los vehículos y elementos que obstruyan la vía. Comunícate con la aseguradora si aplica. Si hay discusión, riesgo, duda sobre lesiones o no es posible moverlos con seguridad, solicita orientación de la autoridad competente."),
 ("huida_despues_choque", "siniestro", ["me chocaron y el otro carro se voló", "el responsable de un choque se fue", "un vehículo me golpeó y huyó"], "Prioriza tu seguridad y verifica si hay lesionados; si los hay, solicita atención de emergencia. No persigas al vehículo ni te expongas a una confrontación. Conserva datos que recuerdes sin inventarlos: placa completa o parcial, características, dirección de huida, lugar, hora, fotos y testigos. Reporta el hecho ante la autoridad competente y comunica el caso a tu aseguradora según las condiciones de tu póliza. La autoridad, no este tutor, determina responsabilidades."),
 ("ipac", "siniestro", ["necesito copia del informe del accidente", "dónde pido el IPAT", "cómo consigo el reporte del siniestro vial"], "La orientación del Ministerio indica que las copias del Informe Policial de Accidente de Tránsito se solicitan ante el organismo de tránsito de la jurisdicción donde ocurrió el siniestro. La entrega está dirigida a titulares de la información, propietarios o implicados directos. Ten a la mano los datos del hecho y confirma los requisitos actuales directamente con ese organismo."),
 ("licencia_perdida", "licencia", ["perdí mi licencia de conducción", "me robaron el pase", "se me perdió la licencia"], "No uses documentos falsos ni conduzca si la situación exige portar el documento y no puedes acreditarlo conforme a la norma aplicable. Para el duplicado por pérdida o hurto, el Ministerio informa que se requiere copia de la denuncia ante la autoridad competente, documento de identidad y pago de los derechos aplicables; el trámite se realiza ante el organismo de tránsito. Verifica antes los requisitos y costos vigentes en la sede o canal oficial, porque pueden actualizarse."),
 ("licencia_deteriorada", "licencia", ["mi licencia está dañada", "mi pase se partió", "la licencia de conducción está ilegible"], "Solicita orientación para el duplicado ante un organismo de tránsito. Para deterioro, el Ministerio señala que debes presentar la licencia original deteriorada, tu documento de identificación y pagar los derechos que correspondan. Confirma el procedimiento y costo vigente en el organismo de tránsito antes de desplazarte."),
 ("tarjeta_propiedad_perdida", "tramite", ["perdí la tarjeta de propiedad", "no encuentro la licencia de tránsito del carro", "se me extravió la tarjeta de propiedad"], "Gestiona el duplicado de la licencia de tránsito ante el organismo de tránsito correspondiente y verifica allí los requisitos vigentes. La información oficial indica que para este trámite se exige SOAT vigente. Evita entregar datos del vehículo o pagar a intermediarios no verificados; usa el canal oficial del organismo de tránsito donde está matriculado el vehículo."),
 ("placa_perdida", "tramite", ["perdí una placa del carro", "me robaron la placa", "la placa se dañó"], "No improvises ni fabriques una placa. Acude al organismo de tránsito para consultar el trámite de duplicado o permiso que corresponda por pérdida, hurto o deterioro. Lleva los soportes que te indiquen y verifica requisitos, vigencia del permiso temporal y costos directamente con la entidad, porque cambian según el trámite y la jurisdicción."),
 ("soat_vencido", "soat", ["mi SOAT está vencido", "se venció el seguro obligatorio", "no tengo SOAT vigente"], "No continúes circulando hasta verificar y adquirir una póliza SOAT vigente mediante un canal autorizado. El SOAT es obligatorio para vehículos automotores que transitan en Colombia y cubre daños corporales a personas en un siniestro, no los daños patrimoniales del vehículo. Verifica la vigencia en el RUNT y compra únicamente con una aseguradora o intermediario autorizado; no confíes en enlaces o cuentas personales no verificados."),
 ("soat_verificar", "runt", ["cómo sé si mi SOAT está vigente", "dónde reviso el SOAT", "quiero comprobar el seguro obligatorio"], "Consulta la vigencia por los canales oficiales del RUNT usando los datos solicitados por el portal. La regulación compilada indica que la autoridad contrasta la autenticidad con la información del RUNT y que la póliza puede presentarse física o electrónicamente. Si encuentras una inconsistencia, contacta a la aseguradora emisora y conserva el soporte; no asumas que una captura o mensaje recibido por redes prueba la vigencia."),
 ("soat_falso", "soat", ["creo que me vendieron un SOAT falso", "compré SOAT por internet y desconfío", "el seguro obligatorio no aparece"], "No uses ni compartas un documento cuya autenticidad sea dudosa. Verifica la vigencia en RUNT y comunícate con la aseguradora por su canal oficial. La Superintendencia Financiera recomienda usar canales autorizados y comprobar que la entidad o intermediario esté habilitado. Guarda comprobantes, conversación y datos de pago para hacer una reclamación o reporte ante la entidad competente."),
 ("soat_siniestro", "soat", ["tuve accidente y quiero saber si el SOAT cubre", "me lesioné en un accidente de tránsito", "un peatón resultó lesionado en el choque"], "La Superintendencia Financiera explica que el SOAT ampara daños corporales de las personas lesionadas en accidentes de tránsito, sean pasajeros o peatones, sin definir aquí responsabilidades; no cubre las pérdidas patrimoniales de quien resulte civilmente responsable. Prioriza la atención de urgencias y entrega la información de la póliza cuando la institución o autoridad la solicite. Para una reclamación concreta, consulta a la aseguradora y a la institución de salud."),
 ("fotodeteccion", "simit", ["me llegó una fotomulta", "recibí una notificación de fotodetección", "tengo una multa por cámara"], "No pagues desde enlaces recibidos por mensajes ni asumas que toda comunicación es auténtica. Consulta primero tu estado en el portal oficial del SIMIT y revisa cuál autoridad figura, la fecha, la identificación del acto o comparendo y los canales oficiales de esa autoridad. Si consideras que hay un error, consulta directamente el procedimiento y término aplicable con la autoridad que aparece registrada; este tutor no puede decidir si una sanción es válida."),
 ("comparendo_consulta", "simit", ["cómo reviso si tengo comparendos", "quiero saber si aparezco en SIMIT", "me dijeron que tengo una multa"], "Haz la consulta en el portal oficial del SIMIT y verifica tus datos antes de cualquier pago. Identifica la autoridad que reporta la obligación y conserva el resultado de la consulta. Si no reconoces un registro, contacta a esa autoridad por su canal oficial para pedir orientación sobre el expediente, la notificación y las opciones disponibles. No compartas documentos ni datos bancarios en enlaces enviados por terceros."),
 ("comparendo_no_reconocido", "simit", ["no reconozco un comparendo", "aparece una multa que no es mía", "SIMIT muestra una infracción extraña"], "No ignores el registro ni pagues a un tercero. Guarda una consulta del SIMIT, identifica la autoridad que reportó la obligación y solicita por sus canales oficiales información del acto, la identificación del vehículo o persona involucrada y la forma de ejercer tus derechos. La revisión debe hacerla la autoridad competente; evita afirmar que hubo suplantación sin el soporte del caso."),
 ("pago_falso", "simit", ["me mandaron un link para pagar una multa", "me llaman a cobrar un comparendo", "me ofrecen descuento por WhatsApp para una fotomulta"], "Desconfía de enlaces de pago, llamadas o mensajes no verificados. Consulta primero SIMIT y el sitio oficial de la autoridad de tránsito que figura en el registro. Usa únicamente sus canales institucionales para conocer saldos, procedimientos o pagos. No compartas claves, códigos de verificación, fotos de documentos ni datos financieros por mensajería."),
 ("reten", "runt", ["me paró un agente de tránsito", "qué hago en un retén", "una autoridad me pidió documentos"], "Mantén la calma, ubica el vehículo de forma segura y sigue las instrucciones legítimas de la autoridad. Presenta los documentos que correspondan y evita discutir o intentar evadir el control. Si no entiendes una actuación, pide que te indiquen la entidad, el motivo y el soporte del procedimiento; luego usa los canales institucionales para verificarlo. No ofrezcas pagos informales ni entregues datos a personas que no puedas identificar como autoridad competente."),
 ("compra_usado", "runt", ["voy a comprar un carro usado", "quiero comprar una moto de segunda", "qué reviso antes de comprar un vehículo usado"], "Antes de entregar dinero, consulta la información del vehículo en los canales oficiales del RUNT con los datos permitidos y verifica la identidad del vendedor. Exige que el traspaso se haga ante el organismo de tránsito; el Ministerio advierte que quien vende debe realizarlo o continúa figurando como propietario. No entregues pagos totales ni firmes documentos incompletos sin confirmar el trámite y la situación jurídica del vehículo."),
 ("venta_traspaso", "tramite", ["vendí el carro y no hicieron traspaso", "el comprador no hizo el traspaso", "todavía aparezco como dueño del vehículo que vendí"], "Actúa pronto ante el organismo de tránsito donde está matriculado el vehículo y pide orientación sobre el trámite aplicable. El Ministerio indica que el vendedor debe efectuar la entrega material y el traspaso; de no hacerlo, puede continuar figurando como propietario. Conserva contrato, comprobantes, comunicaciones y datos de la operación. La solución concreta depende de los documentos y del caso, por lo que debe revisarla la entidad competente."),
]

def make_row(idx: int, category: str, source_key: str, question: str, answer: str) -> dict:
    return {"id": f"practical_{idx:04d}", "categoria": category, "requiere_verificacion_actual": True,
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}, {"role": "assistant", "content": answer}], "fuentes": [SOURCES[source_key]]}

def write(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")

def main() -> None:
    rows = []
    idx = 1
    suffixes = [" ¿Qué hago?", " Necesito una guía segura.", " Explícame los pasos sin inventar información.", " ¿A qué entidad debo verificarlo?"]
    for category, source, questions, answer in CARDS:
        for question in questions:
            for suffix in suffixes:
                rows.append(make_row(idx, category, source, question.capitalize() + suffix, answer))
                idx += 1
    # Casos preventivos cotidianos para completar una distribución redonda de 240.
    extra_questions = [
        "Voy a viajar por carretera y quiero salir con mis documentos en orden",
        "Antes de conducir quiero revisar que el vehículo esté listo legalmente",
        "No estoy seguro de la vigencia de los documentos de mi carro",
        "Voy a prestar mi vehículo a un familiar",
        "Voy a manejar de noche por carretera",
        "Tengo una consulta de tránsito pero no sé cuál entidad responde",
        "Necesito pagar un trámite de vehículo por internet",
        "Quiero guardar evidencias después de un choque leve",
        "Me ofrecieron hacer un trámite de tránsito por fuera de la entidad",
        "Quiero verificar que una comunicación de tránsito sea auténtica",
        "Me preocupa conducir con un documento extraviado",
        "Necesito orientación preventiva antes de viajar",
    ]
    preventive = (
        "Antes de salir, verifica por canales oficiales la vigencia del SOAT y los "
        "documentos aplicables, y revisa las condiciones básicas de seguridad del vehículo. "
        "No entregues datos personales, pagos o documentos a enlaces o intermediarios no "
        "verificados. Si ocurre un hecho en vía, prioriza la vida y la seguridad; para un "
        "trámite específico confirma requisitos actuales con el organismo de tránsito o RUNT."
    )
    for question in extra_questions:
        rows.append(make_row(idx, "prevencion_y_verificacion", "runt", question + ". ¿Qué debo hacer?", preventive)); idx += 1
    assert len(rows) == 240
    rng = random.Random(20261019); shuffled = rows.copy(); rng.shuffle(shuffled)
    OUT.mkdir(parents=True, exist_ok=True)
    write(OUT / "dataset_practico_240.jsonl", rows)
    write(OUT / "train_practico_192.jsonl", shuffled[:192])
    write(OUT / "valid_practico_24.jsonl", shuffled[192:216])
    write(OUT / "test_practico_24.jsonl", shuffled[216:])
    (ROOT / "reports" / "sft_practical_v2_dataset.md").write_text(
        "# Dataset SFT práctico v2\n\n- 240 ejemplos prácticos: siniestros, documentos, SOAT, comparendos y trámites.\n- Cada caso incluye una fuente institucional colombiana y evita montos o plazos variables.\n- División 192/24/24; el test no se usa para actualizar pesos.\n", encoding="utf-8")
    print({"examples": len(rows), "train": 192, "valid": 24, "test": 24})

if __name__ == "__main__":
    main()
