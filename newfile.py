import time
import requests
import json
import threading
from datetime import datetime

# =========================================================
# ⚙️ CONFIGURACIÓN - COLOCA AQUÍ TUS DATOS DE TELEGRAM
# =========================================================
TOKEN_TELEGRAM = "8817025287:AAHIEE1k9IEnqLVE4usnIJMzgQca6IX9lEc"
CHAT_ID = "5498251198Python"
# =========================================================

URL_BASE = f"https://api.telegram.org/bot{TOKEN_TELEGRAM}"

# Tus 3 divisas enfoque para Pocket Option
DIVISAS_POCKET = {
    "EURUSDT": "EUR/USD",
    "GBPUSDT": "GBP/USD",
    "BTCUSDT":  "USD/JPY"  # Espejo de alta velocidad
}

def enviar_mensaje(texto):
    url = f"{URL_BASE}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": texto, "parse_mode": "Markdown"}
    try:
        requests.post(url, json=payload)
    except Exception:
        pass

def tracking_pocket_stream(ticker, nombre_comun):
    """
    Rastrea el flujo numérico en tiempo real.
    Detecta anomalías en el minuto 3 (2 minutos antes del cierre) para dar más tiempo.
    """
    print(f"📡 [Radar Pocket] Conectado al flujo numérico de {nombre_comun}...")
    url_feed = f"https://api.binance.com/api/v3/ticker/price?symbol={ticker}"
    
    precios_recientes = []
    
    while True:
        try:
            ahora = datetime.now()
            
            # Captura el pulso del precio cada 200ms
            res = requests.get(url_feed, timeout=1.5).json()
            precio_actual = float(res["price"])
            
            precios_recientes.append(precio_actual)
            
            if len(precios_recientes) > 45:
                precios_recientes.pop(0)
                
            # --- CAMBIO CLAVE: Analizamos exactamente en el minuto 3, segundo 00 ---
            if ahora.minute % 5 == 3 and ahora.second == 0:
                if len(precios_recientes) > 15:
                    precio_inicial = precios_recientes[0]
                    precio_final = precios_recientes[-1]
                    
                    distancia = precio_final - precio_inicial
                    aceleracion = abs(distancia)
                    
                    # Umbral de volatilidad para detectar el empuje de la masa a mitad de vela
                    umbral = 4.0 if "BTC" in ticker else 0.00025
                    
                    if aceleracion > umbral:
                        if distancia > 0:
                            direccion = "COMPRA (CALL) 🟢"
                            motivo = "Impulso Alcista: Alta inyección de demanda detectada en el minuto 3."
                        else:
                            direccion = "VENTA (PUT) 🔴"
                            motivo = "Impulso Bajista: Alta inyección de oferta detectada en el minuto 3."
                        
                        disparar_alerta_pocket(nombre_comun, direccion, precio_actual, motivo)
                        time.sleep(2)  # Evita duplicados en el mismo segundo
                        precios_recientes.clear()
                        
        except Exception:
            pass
            
        time.sleep(0.2)

def disparar_alerta_pocket(par, operacion, precio, motivo):
    ahora = datetime.now()
    # Calculamos la hora exacta en la que iniciará el minuto 00 de la siguiente vela M5
    minutos_restantes = 5 - (ahora.minute % 5)
    minuto_entrada = (ahora.minute + minutos_restantes) % 60
    hora_entrada = ahora.replace(minute=minuto_entrada, second=0).strftime("%H:%M:%S")

    texto = (
        "⏳ *ALERTA ANTICIPADA (2 MIN)* ⏳\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💱 *Divisa:* `{par}`\n"
        f"⚡ *Operación:* *{operacion}*\n"
        f"⏱️ *Expiración:* `5 MINUTOS`\n"
        f"🕒 *Entrada en Pocket:* `{hora_entrada}`\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 *Estrategia:* `Momentum de Media Vela`\n"
        f"🔬 *Rastro:* __{motivo}__\n"
        f"💵 *Precio ref:* `{precio:.5f}`\n\n"
        "⏳ _Tienes 2 minutos (120s) para abrir Pocket Option y programar el par con calma._"
    )
    enviar_mensaje(texto)

def iniciar_bot_pocket():
    enviar_mensaje(
        "🚀 *BOT POCKET OPTION (ALERTA 2 MIN) ACTIVADO* 🚀\n\n"
        "Monitoreando la actividad en EUR/USD, GBP/USD y USD/JPY.\n"
        "Señales configuradas con 120 segundos de anticipación."
    )
    print("Escáner Pocket Option con alerta previa de 2 minutos iniciado...")
    
    for ticker, nombre_comun in DIVISAS_POCKET.items():
        hilo = threading.Thread(target=tracking_pocket_stream, args=(ticker, nombre_comun), daemon=True)
        hilo.start()
        time.sleep(0.4)

    while True:
        time.sleep(1)

if __name__ == "__main__":
    if TOKEN_TELEGRAM == "TU_TOKEN_DE_BOT_AQUI" or CHAT_ID == "TU_CHAT_ID_AQUI":
        print("⚠️ Configura tu Token y Chat ID en las líneas 11 y 12.")
    else:
        iniciar_bot_pocket()