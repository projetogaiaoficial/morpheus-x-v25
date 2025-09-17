import websocket
import json
import threading
import time

class FinnhubWebSocketClient:
    def __init__(self, api_key: str, symbols: list, on_data_callback=None):
        self.api_key = api_key
        self.symbols = symbols
        self.on_data_callback = on_data_callback # Callback opcional
        self.ws = None
        self.ws_thread = None
        self.ws_url = f"wss://ws.finnhub.io?token={self.api_key}"

    def _on_message(self, ws, message):
        data = json.loads(message)
        if data["type"] == "trade":
            for trade in data["data"]:
                symbol = trade["s"]
                price = trade["p"]
                volume = trade["v"]
                timestamp = trade["t"]
                # Chama o callback se ele estiver definido
                if self.on_data_callback:
                    self.on_data_callback(symbol, price, volume, timestamp)

    def _on_error(self, ws, error):
        print(f"Erro no WebSocket Finnhub: {error}")

    def _on_close(self, ws, close_status_code, close_msg):
        print("Conexão WebSocket Finnhub fechada")

    def _on_open(self, ws):
        print("Conexão WebSocket Finnhub aberta. Subscrevendo aos símbolos...")
        for symbol in self.symbols:
            subscribe_msg = json.dumps({"type": "subscribe", "symbol": symbol})
            ws.send(subscribe_msg)
            print(f"Subscrevendo a {symbol}...")

    def start(self):
        print("Iniciando conexão WebSocket Finnhub...")
        self.ws = websocket.WebSocketApp(self.ws_url,
                                    on_open=self._on_open,
                                    on_message=self._on_message,
                                    on_error=self._on_error,
                                    on_close=self._on_close)

        self.ws_thread = threading.Thread(target=self.ws.run_forever)
        self.ws_thread.daemon = True
        self.ws_thread.start()

    def stop(self):
        if self.ws:
            print("Parando conexão WebSocket Finnhub...")
            self.ws.close()
            if self.ws_thread and self.ws_thread.is_alive():
                self.ws_thread.join(timeout=5) # Espera a thread terminar

# Exemplo de uso (para testes internos)
if __name__ == "__main__":
    # Função de callback de exemplo
    def process_finnhub_data(symbol, price, volume, timestamp):
        print(f"[CALLBACK] Símbolo: {symbol} | Preço: {price} | Volume: {volume} | Timestamp: {timestamp}")

    # Configurações de exemplo
    API_KEY = "d2dl82hr01qi5pq668q0d2dl82hr01qi5pq668qg"  # Substitua pela sua chave real
    SYMBOLS = [
        "OANDA:EUR_USD",
        "OANDA:USD_JPY"
    ]

    client = FinnhubWebSocketClient(API_KEY, SYMBOLS, process_finnhub_data)
    client.start()

    try:
        while True:
            time.sleep(1) # Mantém o script rodando
    except KeyboardInterrupt:
        client.stop()
        print("Extração de dados Finnhub parada.")


