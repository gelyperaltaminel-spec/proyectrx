from main import app
from modulos.gemini_rx import precargar_indice_en_segundo_plano
from modulos.xrv_motor import precargar_en_segundo_plano

server = app.server

precargar_indice_en_segundo_plano()
precargar_en_segundo_plano()
