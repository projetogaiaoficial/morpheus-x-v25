from flask import Blueprint, jsonify, request
import threading
import time
import random
from datetime import datetime

morpheus_bp = Blueprint('morpheus', __name__)

# Global state for the bot
bot_state = {
    'status': 'offline',
    'signals': [],
    'metrics': {
        'accuracy': 0.0,
        'total_signals': 0,
        'active_symbols': 0,
        'uptime': '00:00:00'
    },
    'start_time': None,
    'thread': None,
    'running': False
}

# Simulated symbols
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

PATTERNS = ['golden_cross', 'death_cross', 'overbought', 'oversold']

def generate_signal():
    """Generate a random trading signal"""
    return {
        'id': int(time.time() * 1000),
        'symbol': random.choice(SYMBOLS).replace('OANDA:', ''),
        'pattern': random.choice(PATTERNS),
        'strength': round(random.uniform(0.6, 0.95), 2),
        'timestamp': datetime.now().strftime('%H:%M:%S'),
        'price': round(random.uniform(1.0, 2.0), 5),
        'volume': random.randint(1000, 10000)
    }

def bot_worker():
    """Background worker that generates signals when bot is running"""
    while bot_state['running']:
        if bot_state['status'] == 'online':
            # Generate new signal
            signal = generate_signal()
            bot_state['signals'].insert(0, signal)
            
            # Keep only last 50 signals
            if len(bot_state['signals']) > 50:
                bot_state['signals'] = bot_state['signals'][:50]
            
            # Update metrics
            bot_state['metrics']['total_signals'] += 1
            bot_state['metrics']['accuracy'] = round(random.uniform(75, 95), 1)
            bot_state['metrics']['active_symbols'] = random.randint(8, 10)
            
            # Update uptime
            if bot_state['start_time']:
                uptime_seconds = int(time.time() - bot_state['start_time'])
                hours = uptime_seconds // 3600
                minutes = (uptime_seconds % 3600) // 60
                seconds = uptime_seconds % 60
                bot_state['metrics']['uptime'] = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        
        time.sleep(random.uniform(2, 5))  # Generate signal every 2-5 seconds

@morpheus_bp.route('/bot/status', methods=['GET'])
def get_bot_status():
    """Get current bot status and metrics"""
    return jsonify({
        'status': bot_state['status'],
        'metrics': bot_state['metrics'],
        'signals_count': len(bot_state['signals'])
    })

@morpheus_bp.route('/bot/start', methods=['POST'])
def start_bot():
    """Start the trading bot"""
    if bot_state['status'] == 'offline':
        bot_state['status'] = 'online'
        bot_state['start_time'] = time.time()
        bot_state['running'] = True
        
        # Start background worker thread
        if bot_state['thread'] is None or not bot_state['thread'].is_alive():
            bot_state['thread'] = threading.Thread(target=bot_worker, daemon=True)
            bot_state['thread'].start()
        
        return jsonify({
            'success': True,
            'message': 'Morpheus X v25 bot started successfully',
            'status': bot_state['status']
        })
    else:
        return jsonify({
            'success': False,
            'message': 'Bot is already running',
            'status': bot_state['status']
        })

@morpheus_bp.route('/bot/stop', methods=['POST'])
def stop_bot():
    """Stop the trading bot"""
    if bot_state['status'] == 'online':
        bot_state['status'] = 'offline'
        bot_state['start_time'] = None
        
        return jsonify({
            'success': True,
            'message': 'Morpheus X v25 bot stopped successfully',
            'status': bot_state['status']
        })
    else:
        return jsonify({
            'success': False,
            'message': 'Bot is already stopped',
            'status': bot_state['status']
        })

@morpheus_bp.route('/signals', methods=['GET'])
def get_signals():
    """Get recent trading signals"""
    limit = request.args.get('limit', 20, type=int)
    return jsonify({
        'signals': bot_state['signals'][:limit],
        'total': len(bot_state['signals'])
    })

@morpheus_bp.route('/metrics', methods=['GET'])
def get_metrics():
    """Get bot performance metrics"""
    return jsonify(bot_state['metrics'])

@morpheus_bp.route('/symbols', methods=['GET'])
def get_symbols():
    """Get list of trading symbols"""
    return jsonify({
        'symbols': [symbol.replace('OANDA:', '') for symbol in SYMBOLS],
        'total': len(SYMBOLS)
    })

@morpheus_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Morpheus X v25 Backend',
        'version': '25.0.0',
        'timestamp': datetime.now().isoformat()
    })

