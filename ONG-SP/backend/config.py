# =============================================
# ARQUIVO: config.py
# Descrição: Configurações centralizadas do sistema ONG-SP
# Autor: Desenvolvedor Web - São Paulo, SP
# Data: 2025-11-05
# =============================================

import os
from datetime import timedelta

class Config:
    """
    Classe de configuração principal do sistema.
    Centraliza todas as configurações de banco de dados, segurança e API.
    """
    
    # =============================================
    # CONFIGURAÇÕES DO BANCO DE DADOS MYSQL (XAMPP)
    # =============================================
    
    # Host do banco de dados (localhost para XAMPP)
    DB_HOST = 'localhost'
    
    # Porta padrão do MySQL no XAMPP
    DB_PORT = 3306
    
    # Nome do usuário do MySQL (padrão XAMPP é 'root')
    DB_USER = 'root'
    
    # Senha do MySQL (padrão XAMPP é vazio '')
    DB_PASSWORD = ''
    
    # Nome do banco de dados
    DB_NAME = 'ongsp_db'
    
    # Charset para conexão (importante para caracteres especiais)
    DB_CHARSET = 'utf8mb4'
    
    # String de conexão completa do banco de dados
    @staticmethod
    def get_database_uri():
        """
        Retorna a URI de conexão do banco de dados formatada.
        Formato: mysql+pymysql://usuario:senha@host:porta/database?charset=utf8mb4
        """
        return f"mysql+pymysql://{Config.DB_USER}:{Config.DB_PASSWORD}@{Config.DB_HOST}:{Config.DB_PORT}/{Config.DB_NAME}?charset={Config.DB_CHARSET}"
    
    # =============================================
    # CONFIGURAÇÕES DA API REST
    # =============================================
    
    # Host da API (localhost para desenvolvimento)
    API_HOST = '127.0.0.1'
    
    # Porta da API (5000 é o padrão do Flask)
    API_PORT = 5000
    
    # Modo debug (True em desenvolvimento, False em produção)
    DEBUG = True
    
    # Chave secreta para sessões e tokens JWT
    # IMPORTANTE: Em produção, use uma chave complexa e armazene em variável de ambiente
    SECRET_KEY = 'ongsp-secret-key-2025-dev-saopaulo'
    
    # Tempo de expiração do token JWT (24 horas)
    JWT_EXPIRATION = timedelta(hours=24)
    
    # =============================================
    # CONFIGURAÇÕES DE SEGURANÇA
    # =============================================
    
    # Algoritmo de hash para senhas (bcrypt é o mais seguro)
    PASSWORD_HASH_METHOD = 'bcrypt'
    
    # Número de rounds do bcrypt (quanto maior, mais seguro e mais lento)
    BCRYPT_ROUNDS = 12
    
    # Tamanho mínimo da senha
    MIN_PASSWORD_LENGTH = 6
    
    # Tamanho máximo da senha
    MAX_PASSWORD_LENGTH = 100
    
    # =============================================
    # CONFIGURAÇÕES DE CORS (Cross-Origin Resource Sharing)
    # =============================================
    
    # Origens permitidas para requisições (frontend)
    CORS_ORIGINS = [
        'http://localhost:5000',
        'http://127.0.0.1:5000',
        'http://localhost:8080',
        'http://127.0.0.1:8080',
        'null'  # Permite file:// protocol para testes locais
    ]
    
    # Métodos HTTP permitidos
    CORS_METHODS = ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS']
    
    # Headers permitidos
    CORS_HEADERS = ['Content-Type', 'Authorization']
    
    # =============================================
    # CONFIGURAÇÕES DE VALIDAÇÃO
    # =============================================
    
    # Tipos de ONG permitidos no sistema
    TIPOS_ONG_PERMITIDOS = [
        'Ong Ambiental',
        'Ong Educacional',
        'Ong Saúde'
    ]
    
    # Tipos de usuário permitidos
    TIPOS_USUARIO_PERMITIDOS = ['usuario', 'admin']
    
    # Regex para validação de e-mail
    EMAIL_REGEX = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    # Regex para validação de celular brasileiro (com DDD)
    # Formato aceito: (11) 98765-4321 ou 11987654321
    CELULAR_REGEX = r'^(\(?\d{2}\)?\s?)?\d{4,5}-?\d{4}$'
    
    # =============================================
    # CONFIGURAÇÕES DE LOGS
    # =============================================
    
    # Nível de log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    LOG_LEVEL = 'DEBUG' if DEBUG else 'INFO'
    
    # Formato do log
    LOG_FORMAT = '[%(asctime)s] %(levelname)s - %(name)s: %(message)s'
    
    # =============================================
    # MENSAGENS DE ERRO PADRÃO
    # =============================================
    
    # Mensagens de erro para respostas da API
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
    
    # Mensagens de sucesso para respostas da API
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
    
    # Número máximo de registros por página na listagem de usuários
    REGISTROS_POR_PAGINA = 50
    
    # =============================================
    # INFORMAÇÕES DO SISTEMA
    # =============================================
    
    # Nome do sistema
    NOME_SISTEMA = 'ONG-SP'
    
    # Versão do sistema
    VERSAO_SISTEMA = '1.0.0'
    
    # Descrição do sistema
    DESCRICAO_SISTEMA = 'Sistema de gerenciamento de ONGs e voluntários do Estado de São Paulo'
    
    # E-mail de contato
    EMAIL_CONTATO = 'contato@ongsp.com.br'


class DevelopmentConfig(Config):
    """
    Configurações específicas para ambiente de desenvolvimento.
    Herda todas as configurações da classe Config.
    """
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """
    Configurações específicas para ambiente de produção.
    Herda todas as configurações da classe Config.
    """
    DEBUG = False
    TESTING = False
    
    # Em produção, a SECRET_KEY deve vir de variável de ambiente
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'ongsp-production-secret-key-change-me'
    
    # Em produção, as credenciais do banco devem vir de variáveis de ambiente
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    DB_NAME = os.environ.get('DB_NAME', 'ongsp_db')


class TestingConfig(Config):
    """
    Configurações específicas para testes automatizados.
    Herda todas as configurações da classe Config.
    """
    TESTING = True
    DEBUG = True
    
    # Banco de dados de teste (separado do banco de produção)
    DB_NAME = 'ongsp_db_test'


# =============================================
# SELEÇÃO DE CONFIGURAÇÃO BASEADA NO AMBIENTE
# =============================================

# Dicionário com as configurações disponíveis
config_por_ambiente = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig
}

# Função para obter a configuração baseada no ambiente
def get_config(ambiente='development'):
    """
    Retorna a classe de configuração apropriada baseada no ambiente.
    
    Args:
        ambiente (str): Nome do ambiente ('development', 'production', 'testing')
    
    Returns:
        Config: Classe de configuração apropriada
    """
    return config_por_ambiente.get(ambiente, DevelopmentConfig)


# =============================================
# FIM DO ARQUIVO
# =============================================