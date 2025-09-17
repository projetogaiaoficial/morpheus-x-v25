# morpheus_v25_core.py

import pandas as pd
import time
from collections import defaultdict
import threading
import json
import websocket
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# --- Configurações Globais ---
API_KEY = "d2dl82hr01qi5pq668q0d2dl82hr01qi5pq668qg"  # Sua chave integrada
SYMBOLS = [
    "OANDA:EUR_USD",
    "OANDA:USD_JPY",
    "OANDA:GBP_USD",
    "OANDA:AUD_USD",
    "OANDA:USD_CAD",
    "OANDA:USD_CHF",
    "OANDA:NZD_USD",
    "OANDA:EUR_GBP",
    "OANDA:EUR_JPY",
    "OANDA:GBP_JPY"
]

# --- Módulo de Reconhecimento de Padrões (nucleus_pattern_m15.py integrado) ---
class PatternRecognitionModule:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.patterns = [] # Aqui serão armazenados os padrões identificados
        self.is_trained = False

    def _generate_features(self, df: pd.DataFrame) -> pd.DataFrame:
        # Garante que o DataFrame tem dados suficientes para calcular as features
        if len(df) < 26: # Período máximo para MACD é 26
            return pd.DataFrame() # Retorna DataFrame vazio se não houver dados suficientes

        df["SMA_5"] = df["close"].rolling(window=5).mean()
        df["SMA_10"] = df["close"].rolling(window=10).mean()
        df["RSI"] = self._calculate_rsi(df["close"])
        df["MACD"], df["Signal_Line"] = self._calculate_macd(df["close"])
        df["Volume_SMA_5"] = df["volume"].rolling(window=5).mean()
        return df

    def _calculate_rsi(self, prices, period=14):
        delta = prices.diff()
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)
        avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
        avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def _calculate_macd(self, prices, fast_period=12, slow_period=26, signal_period=9):
        exp1 = prices.ewm(span=fast_period, adjust=False).mean()
        exp2 = prices.ewm(span=slow_period, adjust=False).mean()
        macd = exp1 - exp2
        signal_line = macd.ewm(span=signal_period, adjust=False).mean()
        return macd, signal_line

    def _label_patterns(self, df: pd.DataFrame) -> pd.Series:
        # Simula a rotulagem de padrões para treinamento.
        # Em um cenário real, isso viria de um dataset pré-rotulado ou de regras complexas.
        conditions = [
            (df["SMA_5"] > df["SMA_10"]) & (df["SMA_5"].shift(1) < df["SMA_10"].shift(1)), # Golden Cross
            (df["SMA_5"] < df["SMA_10"]) & (df["SMA_5"].shift(1) > df["SMA_10"].shift(1)), # Death Cross
            (df["RSI"] > 70), # Overbought
            (df["RSI"] < 30)  # Oversold
        ]
        choices = ["golden_cross", "death_cross", "overbought", "oversold"]
        return pd.Series(np.select(conditions, choices, default="no_pattern"), index=df.index)

    def load_and_train(self, historical_data: pd.DataFrame):
        df = historical_data.copy()
        df = self._generate_features(df)
        
        if df.empty:
            print("Dados insuficientes para gerar features para treinamento.")
            return

        df["pattern"] = self._label_patterns(df)
        
        train_df = df[df["pattern"] != "no_pattern"].copy()
        train_df = train_df.dropna()

        if len(train_df) < 20: # Mínimo de amostras para treinar
            print("Dados insuficientes para treinar o modelo de reconhecimento de padrões.")
            return

        features = ["SMA_5", "SMA_10", "RSI", "MACD", "Signal_Line", "Volume_SMA_5"]
        # Garantir que todas as features existem e não são NaN
        train_df = train_df.dropna(subset=features)
        if train_df.empty:
            print("Dados de treinamento vazios após remoção de NaNs.")
            return

        X = train_df[features]
        y = train_df["pattern"]

        # Verificar se há mais de uma classe no y para stratify
        if len(y.unique()) > 1:
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        else:
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        self.model.fit(X_train, y_train)
        self.is_trained = True
        predictions = self.model.predict(X_test)
        print(f"Acurácia do modelo de reconhecimento de padrões: {accuracy_score(y_test, predictions):.2f}")

    def identify_pattern(self, current_data: pd.DataFrame):
        if not self.is_trained:
            return "untrained", 0.0

        df = current_data.copy()
        df = self._generate_features(df)
        df = df.dropna()

        if df.empty:
            return "no_data", 0.0

        features = ["SMA_5", "SMA_10", "RSI", "MACD", "Signal_Line", "Volume_SMA_5"]
        # Garantir que o ponto de dados atual tem todas as features
        last_data_point = df[features].tail(1)
        if last_data_point.isnull().values.any():
            return "incomplete_data", 0.0

        prediction = self.model.predict(last_data_point)[0]
        proba = self.model.predict_proba(last_data_point).max()

        self.patterns.append({
            "pattern": prediction,
            "strength": proba,
            "timestamp": pd.Timestamp.now()
        })

        return prediction, proba

    def get_latest_pattern(self):
        if self.patterns:
            return self.patterns[-1]
        return None

# --- Cliente WebSocket Finnhub (module_finnhub_websocket.py integrado) ---
class FinnhubWebSocketClient:
    def __init__(self, api_key: str, symbols: list, on_data_callback=None):
        self.api_key = api_key
        self.symbols = symbols
        self.on_data_callback = on_data_callback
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
                self.ws_thread.join(timeout=5)

# --- Morpheus V25 Core ---
class MorpheusV25Core:
    def __init__(self):
        print("Morpheus V25 Core inicializado.")
        self.weighted_brain_system = {}
        self.low_latency_cache = {}
        self.sentiment_analysis_module = None

        self.pattern_recognition_module = PatternRecognitionModule()
        self.finnhub_client = FinnhubWebSocketClient(API_KEY, SYMBOLS, self._on_finnhub_data)

        self.realtime_data_buffer = defaultdict(list)
        self.historical_data = defaultdict(lambda: pd.DataFrame(columns=["open", "high", "low", "close", "volume"])) 

        self.add_strategy("pattern_recognition", self.pattern_recognition_module)

    def add_strategy(self, name, strategy_module):
        self.weighted_brain_system[name] = strategy_module

    def _on_finnhub_data(self, symbol, price, volume, timestamp):
        dt_object = pd.to_datetime(timestamp, unit='ms')
        self.realtime_data_buffer[symbol].append({
            'timestamp': dt_object,
            'price': price,
            'volume': volume
        })
        self._update_historical_data(symbol, dt_object, price, volume)

    def _update_historical_data(self, symbol, timestamp, price, volume):
        # Cria uma nova linha com os dados mais recentes
        new_row_data = {
            'open': price,
            'high': price,
            'low': price,
            'close': price,
            'volume': volume
        }
        new_row_df = pd.DataFrame([new_row_data], index=[timestamp])

        # Concatena com os dados históricos existentes
        current_historical_df = self.historical_data[symbol]
        updated_df = pd.concat([current_historical_df, new_row_df]).sort_index()
        
        # Remove duplicatas baseadas no índice (timestamp) para manter apenas o dado mais recente para um dado timestamp
        updated_df = updated_df[~updated_df.index.duplicated(keep='last')]

        # Manter apenas os últimos N pontos para evitar que o DataFrame cresça indefinidamente
        # Usando resample para agregar dados em velas de 1 minuto (M1) para ter dados mais estruturados
        # Para M15, precisaríamos de uma lógica de agregação mais robusta ou dados de vela diretamente
        # Por simplicidade, vamos manter os últimos 3 dias de dados brutos para o treinamento do modelo de padrões
        self.historical_data[symbol] = updated_df.last('3D') 

    def train_pattern_recognition_models(self):
        print("Treinando modelos de reconhecimento de padrões...")
        for symbol, df in self.historical_data.items():
            if not df.empty and len(df) >= 26: # Mínimo de dados para gerar features (MACD)
                print(f"Treinando para {symbol} com {len(df)} pontos de dados.")
                self.pattern_recognition_module.load_and_train(df)
            else:
                print(f"Dados insuficientes para treinar o modelo de reconhecimento de padrões para {symbol}. (Necessário pelo menos 26 pontos)")

    def process_data(self):
        signals = {}
        for symbol in SYMBOLS:
            current_data_for_symbol = self.historical_data[symbol]
            if not current_data_for_symbol.empty and len(current_data_for_symbol) >= 26: # Mínimo para features
                pattern, strength = self.pattern_recognition_module.identify_pattern(current_data_for_symbol)
                signals[symbol] = {"pattern": pattern, "strength": strength}
                print(f"Símbolo: {symbol} | Padrão: {pattern} | Força: {strength:.2f}")
            else:
                signals[symbol] = {"pattern": "no_data", "strength": 0.0}
                print(f"Símbolo: {symbol} | Dados insuficientes para identificar padrões. (Necessário pelo menos 26 pontos)")
        return signals

    def run(self):
        print("Morpheus V25 Core em execução...")
        self.finnhub_client.start()
        time.sleep(15) # Dar um tempo para a conexão WebSocket ser estabelecida e alguns dados chegarem
        print("Iniciando loop principal do Morpheus V25...")
        try:
            while True:
                self.train_pattern_recognition_models()
                self.process_data()
                time.sleep(60) # Processa a cada 60 segundos (1 minuto)
        except KeyboardInterrupt:
            print("Morpheus V25 Core interrompido.")
            self.finnhub_client.stop()

if __name__ == "__main__":
    bot = MorpheusV25Core()
    bot.run()


