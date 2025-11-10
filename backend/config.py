# =============================================
# ARQUIVO: config.py - CORRIGIDO PARA GO LIVE
# =============================================

import os
from datetime import timedelta

class Config:
    """Classe de configuração principal do sistema"""
    
    # =============================================
    # CONFIGURAÇÕES DO BANCO DE DADOS MYSQL (XAMPP)
    # =============================================
    
    DB_HOST = 'localhost'
    DB_PORT = 3306
    DB_USER = 'root'
    DB_PASSWORD = ''
    DB_NAME = 'ongsp_db'
    DB_CHARSET = 'utf8mb4'
    
    @staticmethod
    def get_database_uri():
        return f"mysql+pymysql://{Config.DB_USER}:{Config.DB_PASSWORD}@{Config.DB_HOST}:{Config.DB_PORT}/{Config.DB_NAME}?charset={Config.DB_CHARSET}"
    
    # =============================================
    # CONFIGURAÇÕES DA API REST
    # =============================================
    
    API_HOST = '127.0.0.1'
    API_PORT = 5000
    DEBUG = True
    SECRET_KEY = 'ongsp-secret-key-2025-dev-saopaulo'
    JWT_EXPIRATION = timedelta(hours=24)
    
    # =============================================
    # CONFIGURAÇÕES DE SEGURANÇA
    # =============================================
    
    PASSWORD_HASH_METHOD = 'bcrypt'
    BCRYPT_ROUNDS = 12
    MIN_PASSWORD_LENGTH = 6
    MAX_PASSWORD_LENGTH = 100
    
    # =============================================
    # CONFIGURAÇÕES DE CORS - CORRIGIDO PARA GO LIVE
    # =============================================
    
    # Origens permitidas (TODAS as possíveis)
    CORS_ORIGINS = [
        'http://localhost:5000',
        'http://127.0.0.1:5000',
        'http://localhost:5500',      # Go Live do VS Code
        'http://127.0.0.1:5500',      # Go Live do VS Code
        'http://localhost:8080',
        'http://127.0.0.1:8080',
        'http://localhost:3000',
        'http://127.0.0.1:3000',
        'null'  # Permite file:// protocol
    ]
    
    CORS_METHODS = ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS']
    CORS_HEADERS = ['Content-Type', 'Authorization']
    
    # =============================================
    # CONFIGURAÇÕES DE VALIDAÇÃO
    # =============================================
    
    TIPOS_ONG_PERMITIDOS = [
        'Ong Ambiental',
        'Ong Educacional',
        'Ong Saúde'
    ]
    
    TIPOS_USUARIO_PERMITIDOS = ['usuario', 'admin']
    
    EMAIL_REGEX = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    CELULAR_REGEX = r'^(\(?\d{2}\)?\s?)?\d{4,5}-?\d{4}$'
    
    # =============================================
    # CONFIGURAÇÕES DE LOGS
    # =============================================
    
    LOG_LEVEL = 'DEBUG' if DEBUG else 'INFO'
    LOG_FORMAT = '[%(asctime)s] %(levelname)s - %(name)s: %(message)s'
    
    # =============================================
    # MENSAGENS DE ERRO PADRÃO
    # =============================================
    
    MENSAGENS_ERRO = {
        'email_existente': 'Este e-mail já está cadastrado no sistema.',
        'email_invalido': 'Formato de e-mail inválido.',
        'senha_fraca': f'A senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres.',
        'campos_obrigatorios': 'Todos os campos obrigatórios devem ser preenchidos.',
        'credenciais_invalidas': 'E-mail ou senha incorretos.',
        'usuario_nao_encontrado': 'Usuário não encontrado.',
        'nao_autorizado': 'Você não tem permissão para acessar este recurso.',
        'token_invalido': 'Token de autenticação inválido ou expirado.',
        'ong_invalida': f'Tipo de ONG inválido. Escolha entre: {", ".join(TIPOS_ONG_PERMITIDOS)}',
        'erro_servidor': 'Erro interno do servidor. Tente novamente mais tarde.',
        'usuario_nao_logado': 'Você precisa estar logado para realizar esta ação.',
        'acesso_negado_admin': 'Apenas administradores podem acessar esta página.'
    }
    
    # =============================================
    # MENSAGENS DE SUCESSO PADRÃO
    # =============================================
    
    MENSAGENS_SUCESSO = {
        'cadastro_realizado': 'Cadastro realizado com sucesso!',
        'login_realizado': 'Login realizado com sucesso!',
        'dados_atualizados': 'Dados atualizados com sucesso!',
        'inscricao_realizada': 'Inscrição na ONG realizada com sucesso!',
        'logout_realizado': 'Logout realizado com sucesso!'
    }
    
    # =============================================
    # CONFIGURAÇÕES DE PAGINAÇÃO
    # =============================================
    
    REGISTROS_POR_PAGINA = 50
    
    # =============================================
    # INFORMAÇÕES DO SISTEMA
    # =============================================
    
    NOME_SISTEMA = 'ONG-SP'
    VERSAO_SISTEMA = '1.0.0'
    DESCRICAO_SISTEMA = 'Sistema de gerenciamento de ONGs e voluntários do Estado de São Paulo'
    EMAIL_CONTATO = 'contato@ongsp.com.br'


class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'ongsp-production-secret-key-change-me'
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    DB_NAME = os.environ.get('DB_NAME', 'ongsp_db')


class TestingConfig(Config):
    TESTING = True
    DEBUG = True
    DB_NAME = 'ongsp_db_test'


config_por_ambiente = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig
}

def get_config(ambiente='development'):
    return config_por_ambiente.get(ambiente, DevelopmentConfig)