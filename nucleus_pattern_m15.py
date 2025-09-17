# nucleus_pattern_m15.py

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import numpy as np

class PatternRecognitionModule:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.patterns = [] # Aqui serão armazenados os padrões identificados
        self.is_trained = False

    def _generate_features(self, df: pd.DataFrame) -> pd.DataFrame:
        # Gera features básicas para o modelo de ML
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
        # Exemplo: um padrão de 
        conditions = [
            (df["SMA_5"] > df["SMA_10"]) & (df["SMA_5"].shift(1) < df["SMA_10"].shift(1)), # Golden Cross
            (df["SMA_5"] < df["SMA_10"]) & (df["SMA_5"].shift(1) > df["SMA_10"].shift(1)), # Death Cross
            (df["RSI"] > 70), # Overbought
            (df["RSI"] < 30)  # Oversold
        ]
        choices = ["golden_cross", "death_cross", "overbought", "oversold"]
        return pd.Series(np.select(conditions, choices, default="no_pattern"))

    def load_and_train(self, historical_data: pd.DataFrame):
        df = historical_data.copy()
        df = self._generate_features(df)
        df["pattern"] = self._label_patterns(df)
        
        # Apenas treina com dados que têm padrões identificados
        train_df = df[df["pattern"] != "no_pattern"].copy()
        train_df = train_df.dropna()

        if len(train_df) < 20: # Mínimo de amostras para treinar
            print("Dados insuficientes para treinar o modelo de reconhecimento de padrões.")
            return

        features = ["SMA_5", "SMA_10", "RSI", "MACD", "Signal_Line", "Volume_SMA_5"]
        X = train_df[features]
        y = train_df["pattern"]

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        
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
        last_data_point = df[features].tail(1)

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

# Exemplo de uso (para testes internos)
if __name__ == "__main__":
    # Gerar dados históricos fictícios
    dates = pd.to_datetime(pd.date_range(start='2023-01-01', periods=200, freq='D'))
    close_prices = 100 + np.random.randn(200).cumsum()
    data = {
        'open': close_prices - np.random.rand(200) * 2,
        'high': close_prices + np.random.rand(200),
        'low': close_prices - np.random.rand(200),
        'close': close_prices,
        'volume': np.random.randint(1000, 5000, size=200)
    }
    historical_df = pd.DataFrame(data, index=dates)

    # Instanciar e usar o módulo
    pattern_module = PatternRecognitionModule()
    pattern_module.load_and_train(historical_df)

    # Simular dados atuais
    current_data = historical_df.tail(20) # Usa os últimos 20 pontos como dados "atuais"

    pattern, strength = pattern_module.identify_pattern(current_data)
    print(f"Padrão identificado: {pattern} com força {strength:.2f}")
    print(f"Último padrão registrado: {pattern_module.get_latest_pattern()}")


