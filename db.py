from pathlib import Path
import json
from mysql.connector import pooling, Error
from mysql.connector.pooling import PooledMySQLConnection
from password_encrypt import pw_decrypt



class SecureConfigManager:
    _instance = None

    def __new__(cls, config_path:str, default_config:dict):
        if not cls._instance:
            cls._instance = super().__new__(cls)
            cls._instance._initialize(config_path, default_config)
        return cls._instance

    def _initialize(self,config_path:str, default_config:dict):
        """
        从配置文件中读取json
        """
        self.config_path:Path = Path(config_path)
        self.default = default_config or {}
        self.config = None
        self._decrypted_pass = None

        if not self.config_path.exists():
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            self._save(self.default)
            self.config = self.default.copy()
        try:
            with open(self.config_path, mode='r') as f:
                config_content = f.read()
                self.config = json.loads(config_content)
        except (json.JSONDecodeError, FileNotFoundError) as e:
            self._save(self.default)
            self.config = self.default.copy()

    def _save(self,data:dict) -> None:
        data = data.copy()
        data.pop("pass", None)
        with open(self.config_path, mode='w') as f:
            json.dump(data, f, indent=2)


    def get_connection_params(self) -> dict:
        if not self._decrypted_pass:
            entrypted_pass:str = self.config.get("pass", "")
            private_key = self.config.get("private_key_str", "")
            try:
                _pass:str = pw_decrypt(private_key, entrypted_pass)
                self._decrypted_pass = _pass
            except Exception as e:
                raise RuntimeError("安全认证失败")
            params = {
                "host": self.config['host'],
                "ip": self.config['ip'],
                'database': self.config['database'],
                'user': self.config['user'],
                'password':self._decrypted_pass
            }
            return params


class PricingResult:
    __slots__ = ()

    def __init__(self):
        pass


    def to_update_tuple(self):
        pass

    def to_tuple(self):
        pass

class PricingDB:
    INSERT_SQL = """

    """

    UPDATE_SQL = """

    """

    SELECT_ALL_SQL = """

    """

    def __init__(self, config_manager:SecureConfigManager):
        self.config_manager = config_manager
        params = self.config_manager.get_connection_params()
        self.pool = pooling.MySQLConnectionPool(
            pool_size=5,
            pool_name="pricing_pool",
            **params
        )

    def _get_connection(self) -> PooledMySQLConnection:
        return self.pool.get_connection()

    def update_result(self, result:PricingResult):
        try:
            with self._get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(self.UPDATE_SQL, result.to_update_tuple())
                    cursor.commit()
        except Error as e:
            raise


    def insert_result(self, result:PricingResult):
        pass

    def get_all_results(self) -> list:
        pass


