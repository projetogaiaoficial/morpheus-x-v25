import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Activity, TrendingUp, TrendingDown, Zap, Eye, Brain } from 'lucide-react';

const Dashboard = () => {
  const [botStatus, setBotStatus] = useState('offline');
  const [signals, setSignals] = useState([]);
  const [metrics, setMetrics] = useState({
    accuracy: 0,
    totalSignals: 0,
    activeSymbols: 0,
    uptime: '00:00:00'
  });

  // Simulate real-time data
  useEffect(() => {
    const interval = setInterval(() => {
      // Simulate new signals
      const newSignal = {
        id: Date.now(),
        symbol: ['EUR_USD', 'USD_JPY', 'GBP_USD', 'AUD_USD'][Math.floor(Math.random() * 4)],
        pattern: ['golden_cross', 'death_cross', 'overbought', 'oversold'][Math.floor(Math.random() * 4)],
        strength: (Math.random() * 0.4 + 0.6).toFixed(2),
        timestamp: new Date().toLocaleTimeString()
      };

      setSignals(prev => [newSignal, ...prev.slice(0, 9)]);
      
      // Update metrics
      setMetrics(prev => ({
        ...prev,
        accuracy: (Math.random() * 20 + 75).toFixed(1),
        totalSignals: prev.totalSignals + 1,
        activeSymbols: Math.floor(Math.random() * 3) + 8
      }));
    }, 3000);

    return () => clearInterval(interval);
  }, []);

  const toggleBot = () => {
    setBotStatus(prev => prev === 'online' ? 'offline' : 'online');
  };

  const getPatternIcon = (pattern) => {
    switch (pattern) {
      case 'golden_cross':
        return <TrendingUp className="w-4 h-4 text-green-400" />;
      case 'death_cross':
        return <TrendingDown className="w-4 h-4 text-red-400" />;
      case 'overbought':
        return <Zap className="w-4 h-4 text-yellow-400" />;
      case 'oversold':
        return <Eye className="w-4 h-4 text-blue-400" />;
      default:
        return <Brain className="w-4 h-4" />;
    }
  };

  const getPatternColor = (pattern) => {
    switch (pattern) {
      case 'golden_cross':
        return 'bg-green-900 text-green-400 border-green-400';
      case 'death_cross':
        return 'bg-red-900 text-red-400 border-red-400';
      case 'overbought':
        return 'bg-yellow-900 text-yellow-400 border-yellow-400';
      case 'oversold':
        return 'bg-blue-900 text-blue-400 border-blue-400';
      default:
        return 'bg-gray-900 text-gray-400 border-gray-400';
    }
  };

  return (
    <div className="min-h-screen bg-background p-6">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-4xl font-bold neon-glow mb-2 typing-animation">
          MORPHEUS X v25
        </h1>
        <p className="text-muted-foreground">Trading Bot Neural Interface</p>
        
        <div className="flex items-center gap-4 mt-4">
          <Button 
            onClick={toggleBot}
            className={`matrix-button ${botStatus === 'online' ? 'bg-primary text-primary-foreground' : ''}`}
          >
            {botStatus === 'online' ? 'STOP BOT' : 'START BOT'}
          </Button>
          
          <div className="flex items-center gap-2">
            <Activity className={`w-4 h-4 ${botStatus === 'online' ? 'status-online pulse' : 'status-offline'}`} />
            <span className={botStatus === 'online' ? 'status-online' : 'status-offline'}>
              {botStatus.toUpperCase()}
            </span>
          </div>
        </div>
      </div>

      {/* Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <Card className="neon-border bg-card/50 backdrop-blur">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Accuracy</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold neon-glow">{metrics.accuracy}%</div>
          </CardContent>
        </Card>

        <Card className="neon-border bg-card/50 backdrop-blur">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Total Signals</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold neon-glow">{metrics.totalSignals}</div>
          </CardContent>
        </Card>

        <Card className="neon-border bg-card/50 backdrop-blur">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Active Symbols</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold neon-glow">{metrics.activeSymbols}</div>
          </CardContent>
        </Card>

        <Card className="neon-border bg-card/50 backdrop-blur">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Uptime</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold neon-glow">{metrics.uptime}</div>
          </CardContent>
        </Card>
      </div>

      {/* Signals Feed */}
      <Card className="neon-border bg-card/50 backdrop-blur scan-lines">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Brain className="w-5 h-5" />
            Neural Pattern Recognition Feed
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3 max-h-96 overflow-y-auto">
            {signals.length === 0 ? (
              <div className="text-center text-muted-foreground py-8">
                <Brain className="w-12 h-12 mx-auto mb-4 opacity-50" />
                <p>Waiting for neural patterns...</p>
                <p className="text-sm">Start the bot to begin pattern recognition</p>
              </div>
            ) : (
              signals.map((signal) => (
                <div key={signal.id} className="flex items-center justify-between p-3 rounded border border-border/50 hover:border-primary/50 transition-colors">
                  <div className="flex items-center gap-3">
                    {getPatternIcon(signal.pattern)}
                    <div>
                      <div className="font-medium">{signal.symbol}</div>
                      <div className="text-sm text-muted-foreground">{signal.timestamp}</div>
                    </div>
                  </div>
                  
                  <div className="flex items-center gap-3">
                    <Badge className={getPatternColor(signal.pattern)}>
                      {signal.pattern.replace('_', ' ').toUpperCase()}
                    </Badge>
                    <div className="text-right">
                      <div className="font-medium neon-glow">{signal.strength}</div>
                      <div className="text-xs text-muted-foreground">strength</div>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Dashboard;

