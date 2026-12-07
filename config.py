import os

# ==========================================
# CAMINHOS
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(DATA_DIR, exist_ok=True)

INPUT_FILE = os.path.join(DATA_DIR, "estudo.xlsx")
OUTPUT_FILE = os.path.join(DATA_DIR, "estudo_resultado.xlsx")
CACHE_DB = os.path.join(DATA_DIR, "cache_ceps.db")


# ==========================================
# CONFIGURAÇÕES DAS APIS
# ==========================================

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"

USER_AGENT = "PertoDeCasa/1.0 (seu-email@exemplo.com)"

VIACEP_URL_TEMPLATE = "https://viacep.com.br/ws/{cep}/json/"


# ==========================================
# RATE LIMIT E RETRIES
# ==========================================

REQUEST_INTERVAL_SEC = 1.0
MAX_RETRIES = 3
BACKOFF_BASE_SEC = 1.6


# ==========================================
# ABAS DO EXCEL
# ==========================================

SHEET_COLABORADORES = "colaboradores"
SHEET_ESCRITORIOS = "escritorios"


# ==========================================
# COLUNAS DOS COLABORADORES
# ==========================================

COL_ID = "id_colaborador"
COL_NOME = "nome"
COL_CPF = "cpf"
COL_CEP_RES = "cep_residencia"
COL_ESCRITORIO_ATUAL = "escritorio_atual"


# ==========================================
# COLUNAS DOS ESCRITÓRIOS
# ==========================================

COL_ID_ESCRITORIO = "id_escritorio"
COL_NOME_ESCRITORIO = "nome_escritorio"
COL_CEP_ESCRITORIO = "cep_escritorio"