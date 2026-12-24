import os

import numpy as np
from dotenv import load_dotenv

# VARIABLES
roi_alfa_channel = 10  # 0-przezroczyste
available_cmaps = ["gray", "viridis", "plasma", "inferno", "magma", "cividis"]
allowed_attribute_types = (int, float, str, bool, list, dict, set, tuple, np.ndarray)
reversed_polling_rate_ratio = 10

load_dotenv()
# DATABASE
driver = os.getenv("DB_DRIVER")
user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
hostname = os.getenv("DB_HOSTNAME")
port = os.getenv("DB_PORT")
database_name = os.getenv("DB_NAME")
conn_str = f"DRIVER={driver};DATABASE={database_name};UID={user};PWD={password};SERVER={hostname};PORT={port}"
