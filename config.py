"""
Configuration management for the Autonomous Market Prediction Engine.
Centralized configuration with environment variable fallbacks.
"""
import os
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from pathlib import Path
import json

@dataclass
class ExchangeConfig:
    """Configuration for cryptocurrency exchange connections"""
    name: str = "binance"
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    testnet: bool = True
    rate_limit: int = 1000
    timeout: int = 30000
    
@dataclass
class FirebaseConfig:
    """Configuration for Firebase/Firestore integration"""
    project_id: Optional[str] = None
    credentials_path: Optional[str] = None
    collection_prefix: str = "market_engine"
    
@dataclass
class ModelConfig:
    """Configuration for ML models"""
    feature_window: int = 100
    prediction_horizon: int = 5
    retrain_interval_hours: int = 24
    model_storage_path: str = "./models"
    ensemble_size: int = 3
    
@dataclass
class TradingConfig:
    """Configuration for trading execution"""
    max_position_size: float = 0.1  # 10% of portfolio
    stop_loss_pct: float = 0.02  # 2%
    take_profit_pct: float = 0.05  # 5%
    max_daily_trades: int = 10
    risk_free_rate: float = 0.02
    
@dataclass
class Config:
    """Main configuration container"""
    exchange: ExchangeConfig
    firebase: FirebaseConfig
    model: ModelConfig
    trading: TradingConfig
    log_level: str = "INFO"
    symbols: List[str] = None
    data_refresh_seconds: int = 60
    
    def __post_init__(self):
        """Initialize with environment variables"""
        if self.symbols is None:
            self.symbols = ["BTC/USDT", "ETH/USDT", "BNB/USDT"]
            
        # Load from environment variables
        self.exchange.api_key = os.getenv("EXCHANGE_API_KEY", self.exchange.api_key)
        self.exchange.api_secret = os.getenv("EXCHANGE_API_SECRET", self.exchange.api_secret)
        self.firebase.project_id = os.getenv("FIREBASE_PROJECT_ID", self.firebase.project_id)
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary for logging"""
        return {
            "exchange": self.exchange.__dict__,
            "firebase": self.firebase.__dict__,
            "model": self.model.__dict__,
            "trading": self.trading.__dict__,
            "log_level": self.log_level,
            "symbols": self.symbols
        }

# Singleton configuration instance
_config_instance: Optional[Config] = None

def get_config() -> Config:
    """Get or create configuration instance"""
    global _config_instance
    if _config_instance is None:
        _config_instance = Config(
            exchange=ExchangeConfig(),
            firebase=FirebaseConfig(),
            model=ModelConfig(),
            trading=TradingConfig()
        )
    return _config_instance

def load_config_from_file(filepath: str) -> Config:
    """Load configuration from JSON file"""
    try:
        with open(filepath, 'r') as f:
            config_data = json.load(f)
            
        return Config(
            exchange=ExchangeConfig(**config_data.get('exchange', {})),
            firebase=FirebaseConfig(**config_data.get('firebase', {})),
            model=ModelConfig(**config_data.get('model', {})),
            trading=TradingConfig(**config_data.get('trading', {})),
            log_level=config_data.get('log_level', 'INFO'),
            symbols=config_data.get('symbols', ["BTC/USDT"])
        )
    except FileNotFoundError:
        print(f"Config file {filepath} not found, using defaults")
        return get_config()
    except json.JSONDecodeError as e:
        print(f"Invalid JSON in config file: {e}")
        return get_config()