# =============================================
# ARQUIVO: api.py
# Descrição: API REST completa para o sistema ONG-SP
# Autor: Desenvolvedor Web - São Paulo, SP
# Data: 2025-11-05
# =============================================

from flask import Flask, request, jsonify, session
from flask_cors import CORS
from functools import wraps
from datetime import datetime
import secrets
from config import Config
from database import Database

# =============================================
# INICIALIZAÇÃO DA APLICAÇÃO FLASK
# =============================================

# Criar instância do Flask
app = Flask(__name__)

# Configurar a aplicação
app.config['SECRET_KEY'] = Config.SECRET_KEY
app.config['JSON_AS_ASCII'] = False  # Permite caracteres especiais no JSON

# Configurar CORS (Cross-Origin Resource Sharing)
CORS(app, origins=Config.CORS_ORIGINS, supports_credentials=True)

# Criar instância do gerenciador de banco de dados
db = Database()

# Criar administrador inicial na inicialização
db.criar_admin_inicial()


# =============================================
# DECORADORES PARA AUTENTICAÇÃO
# =============================================

def login_necessario(f):
    """
    Decorador que verifica se o usuário está logado.
    Usado em rotas que exigem autenticação.
    """
    @wraps(f)
    def decorador(*args, **kwargs):
        if 'usuario_id' not in session:
            return jsonify({
                'sucesso': False,
                'mensagem': Config.MENSAGENS_ERRO['usuario_nao_logado']
            }), 401
        return f(*args, **kwargs)
    return decorador


def admin_necessario(f):
    """
    Decorador que verifica se o usuário é administrador.
    Usado em rotas exclusivas para administradores.
    """
    @wraps(f)
    def decorador(*args, **kwargs):
        if 'usuario_id' not in session:
            return jsonify({
                'sucesso': False,
                'mensagem': Config.MENSAGENS_ERRO['usuario_nao_logado']
            }), 401
        
        if session.get('tipo_usuario') != 'admin':
            return jsonify({
                'sucesso': False,
                'mensagem': Config.MENSAGENS_ERRO['acesso_negado_admin']
            }), 403
        
        return f(*args, **kwargs)
    return decorador


# =============================================
# ROTAS DE AUTENTICAÇÃO
# =============================================

@app.route('/api/cadastro', methods=['POST'])
def cadastrar():
    """
    Endpoint para cadastro de novos usuários.
    
    Método: POST
    Body (JSON): {
        "nome_completo": "string",
        "email": "string",
        "senha": "string",
        "celular": "string",
        "cidade": "string",
        "endereco": "string",
        "bairro": "string"
    }
    
    Retorna:
        JSON: {'sucesso': bool, 'mensagem': str, 'usuario_id': int}
    """
    try:
        # Obter dados do corpo da requisição
        dados = request.get_json()
        
        if not dados:
            return jsonify({
                'sucesso': False,
                'mensagem': Config.MENSAGENS_ERRO['campos_obrigatorios']
            }), 400
        
        # Cadastrar usuário no banco de dados
        resultado = db.cadastrar_usuario(dados)
        
        if resultado['sucesso']:
            # Realizar login automático após cadastro
            usuario = db.buscar_usuario_por_id(resultado['usuario_id'])
            
            # Criar sessão para o usuário
            session['usuario_id'] = usuario['id']
            session['tipo_usuario'] = usuario['tipo_usuario']
            session['nome_completo'] = usuario['nome_completo']
            session['email'] = usuario['email']
            
            return jsonify(resultado), 201
        else:
            return jsonify(resultado), 400
            
    except Exception as e:
        print(f"✗ Erro no endpoint /api/cadastro: {e}")
        return jsonify({
            'sucesso': False,
            'mensagem': Config.MENSAGENS_ERRO['erro_servidor']
        }), 500


@app.route('/api/login', methods=['POST'])
def login():
    """
    Endpoint para realizar login.
    
    Método: POST
    Body (JSON): {
        "email": "string",
        "senha": "string"
    }
    
    Retorna:
        JSON: {'sucesso': bool, 'mensagem': str, 'usuario': dict}
    """
    try:
        # Obter dados do corpo da requisição
        dados = request.get_json()
        
        if not dados or 'email' not in dados or 'senha' not in dados:
            return jsonify({
                'sucesso': False,
                'mensagem': Config.MENSAGENS_ERRO['campos_obrigatorios']
            }), 400
        
        # Realizar login
        resultado = db.realizar_login(dados['email'], dados['senha'])
        
        if resultado['sucesso']:
            # Criar sessão para o usuário
            usuario = resultado['usuario']
            session['usuario_id'] = usuario['id']
            session['tipo_usuario'] = usuario['tipo_usuario']
            session['nome_completo'] = usuario['nome_completo']
            session['email'] = usuario['email']
            
            return jsonify(resultado), 200
        else:
            return jsonify(resultado), 401
            
    except Exception as e:
        print(f"✗ Erro no endpoint /api/login: {e}")
        return jsonify({
            'sucesso': False,
            'mensagem': Config.MENSAGENS_ERRO['erro_servidor']
        }), 500


@app.route('/api/logout', methods=['POST'])
@login_necessario
def logout():
    """
    Endpoint para realizar logout.
    
    Método: POST
    
    Retorna:
        JSON: {'sucesso': bool, 'mensagem': str}
    """
    try:
        # Limpar sessão
        session.clear()
        
        return jsonify({
            'sucesso': True,
            'mensagem': Config.MENSAGENS_SUCESSO['logout_realizado']
        }), 200
        
    except Exception as e:
        print(f"✗ Erro no endpoint /api/logout: {e}")
        return jsonify({
            'sucesso': False,
            'mensagem': Config.MENSAGENS_ERRO['erro_servidor']
        }), 500


@app.route('/api/verificar-sessao', methods=['GET'])
def verificar_sessao():
    """
    Endpoint para verificar se o usuário está logado.
    
    Método: GET
    
    Retorna:
        JSON: {'logado': bool, 'usuario': dict ou None}
    """
    try:
        if 'usuario_id' in session:
            return jsonify({
                'logado': True,
                'usuario': {
                    'id': session['usuario_id'],
                    'nome_completo': session['nome_completo'],
                    'email': session['email'],
                    'tipo_usuario': session['tipo_usuario']
                }
            }), 200
        else:
            return jsonify({
                'logado': False,
                'usuario': None
            }), 200
            
    except Exception as e:
        print(f"✗ Erro no endpoint /api/verificar-sessao: {e}")
        return jsonify({
            'logado': False,
            'usuario': None
        }), 500


# =============================================
# ROTAS DE USUÁRIO
# =============================================

@app.route('/api/usuario/dados', methods=['GET'])
@login_necessario
def obter_dados_usuario():
    """
    Endpoint para obter os dados do usuário logado.
    
    Método: GET
    
    Retorna:
        JSON: {'sucesso': bool, 'usuario': dict}
    """
    try:
        usuario_id = session['usuario_id']
        usuario = db.buscar_usuario_por_id(usuario_id)
        
        if usuario:
            return jsonify({
                'sucesso': True,
                'usuario': usuario
            }), 200
        else:
            return jsonify({
                'sucesso': False,
                'mensagem': Config.MENSAGENS_ERRO['usuario_nao_encontrado']
            }), 404
            
    except Exception as e:
        print(f"✗ Erro no endpoint /api/usuario/dados: {e}")
        return jsonify({
            'sucesso': False,
            'mensagem': Config.MENSAGENS_ERRO['erro_servidor']
        }), 500


@app.route('/api/usuario/atualizar', methods=['PUT'])
@login_necessario
def atualizar_usuario():
    """
    Endpoint para atualizar os dados do usuário logado.
    
    Método: PUT
    Body (JSON): {
        "nome_completo": "string" (opcional),
        "email": "string" (opcional),
        "senha": "string" (opcional),
        "celular": "string" (opcional),
        "cidade": "string" (opcional),
        "endereco": "string" (opcional),
        "bairro": "string" (opcional),
        "ong": "string" (opcional)
    }
    
    Retorna:
        JSON: {'sucesso': bool, 'mensagem': str}
    """
    try:
        usuario_id = session['usuario_id']
        dados = request.get_json()
        
        if not dados:
            return jsonify({
                'sucesso': False,
                'mensagem': Config.MENSAGENS_ERRO['campos_obrigatorios']
            }), 400
        
        # Atualizar dados
        resultado = db.atualizar_dados_usuario(usuario_id, dados)
        
        # Se o e-mail foi atualizado, atualizar a sessão
        if resultado['sucesso'] and 'email' in dados:
            session['email'] = dados['email']
        
        # Se o nome foi atualizado, atualizar a sessão
        if resultado['sucesso'] and 'nome_completo' in dados:
            session['nome_completo'] = dados['nome_completo']
        
        status_code = 200 if resultado['sucesso'] else 400
        return jsonify(resultado), status_code
        
    except Exception as e:
        print(f"✗ Erro no endpoint /api/usuario/atualizar: {e}")
        return jsonify({
            'sucesso': False,
            'mensagem': Config.MENSAGENS_ERRO['erro_servidor']
        }), 500


@app.route('/api/usuario/inscrever-ong', methods=['POST'])
@login_necessario
def inscrever_ong():
    """
    Endpoint para inscrever o usuário em uma ONG.
    
    Método: POST
    Body (JSON): {
        "tipo_ong": "string" ('Ong Ambiental', 'Ong Educacional' ou 'Ong Saúde')
    }
    
    Retorna:
        JSON: {'sucesso': bool, 'mensagem': str}
    """
    try:
        usuario_id = session['usuario_id']
        dados = request.get_json()
        
        if not dados or 'tipo_ong' not in dados:
            return jsonify({
                'sucesso': False,
                'mensagem': Config.MENSAGENS_ERRO['campos_obrigatorios']
            }), 400
        
        # Inscrever na ONG
        resultado = db.inscrever_em_ong(usuario_id, dados['tipo_ong'])
        
        if resultado['sucesso']:
            resultado['mensagem'] = Config.MENSAGENS_SUCESSO['inscricao_realizada']
        
        status_code = 200 if resultado['sucesso'] else 400
        return jsonify(resultado), status_code
        
    except Exception as e:
        print(f"✗ Erro no endpoint /api/usuario/inscrever-ong: {e}")
        return jsonify({
            'sucesso': False,
            'mensagem': Config.MENSAGENS_ERRO['erro_servidor']
        }), 500


# =============================================
# ROTAS DE ADMINISTRADOR
# =============================================

@app.route('/api/admin/usuarios', methods=['GET'])
@admin_necessario
def listar_usuarios():
    """
    Endpoint para listar todos os usuários (apenas para administradores).
    
    Método: GET
    Query Parameters (opcionais):
        - nome: buscar por nome parcial
        - cidade: filtrar por cidade
        - ong: filtrar por tipo de ONG
    
    Retorna:
        JSON: {'sucesso': bool, 'usuarios': list, 'total': int}
    """
    try:
        # Obter filtros da query string
        filtros = {}
        
        if request.args.get('nome'):
            filtros['nome'] = request.args.get('nome')
        
        if request.args.get('cidade'):
            filtros['cidade'] = request.args.get('cidade')
        
        if request.args.get('ong'):
            filtros['ong'] = request.args.get('ong')
        
        # Listar usuários
        usuarios = db.listar_todos_usuarios(filtros if filtros else None)
        
        return jsonify({
            'sucesso': True,
            'usuarios': usuarios,
            'total': len(usuarios)
        }), 200
        
    except Exception as e:
        print(f"✗ Erro no endpoint /api/admin/usuarios: {e}")
        return jsonify({
            'sucesso': False,
            'mensagem': Config.MENSAGENS_ERRO['erro_servidor']
        }), 500


# =============================================
# ROTAS DE INFORMAÇÕES
# =============================================

@app.route('/api/info/tipos-ong', methods=['GET'])
def tipos_ong():
    """
    Endpoint para obter os tipos de ONG disponíveis.
    
    Método: GET
    
    Retorna:
        JSON: {'tipos': list}
    """
    return jsonify({
        'tipos': Config.TIPOS_ONG_PERMITIDOS
    }), 200


@app.route('/api/info/sistema', methods=['GET'])
def info_sistema():
    """
    Endpoint para obter informações do sistema.
    
    Método: GET
    
    Retorna:
        JSON: {'nome': str, 'versao': str, 'descricao': str}
    """
    return jsonify({
        'nome': Config.NOME_SISTEMA,
        'versao': Config.VERSAO_SISTEMA,
        'descricao': Config.DESCRICAO_SISTEMA
    }), 200


# =============================================
# ROTA DE TESTE (HEALTH CHECK)
# =============================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Endpoint para verificar se a API está funcionando.
    
    Método: GET
    
    Retorna:
        JSON: {'status': str, 'timestamp': str}
    """
    return jsonify({
        'status': 'online',
        'timestamp': datetime.now().isoformat()
    }), 200


# =============================================
# TRATAMENTO DE ERROS
# =============================================

@app.errorhandler(404)
def nao_encontrado(erro):
    """Tratamento de erro 404 (Não Encontrado)"""
    return jsonify({
        'sucesso': False,
        'mensagem': 'Endpoint não encontrado.'
    }), 404


@app.errorhandler(405)
def metodo_nao_permitido(erro):
    """Tratamento de erro 405 (Método Não Permitido)"""
    return jsonify({
        'sucesso': False,
        'mensagem': 'Método HTTP não permitido para este endpoint.'
    }), 405


@app.errorhandler(500)
def erro_interno(erro):
    """Tratamento de erro 500 (Erro Interno do Servidor)"""
    print(f"✗ Erro interno do servidor: {erro}")
    return jsonify({
        'sucesso': False,
        'mensagem': Config.MENSAGENS_ERRO['erro_servidor']
    }), 500


# =============================================
# INICIALIZAÇÃO DO SERVIDOR
# =============================================

if __name__ == '__main__':
    print("=" * 60)
    print(f"🚀 Iniciando {Config.NOME_SISTEMA} v{Config.VERSAO_SISTEMA}")
    print(f"📍 Servidor rodando em: http://{Config.API_HOST}:{Config.API_PORT}")
    print(f"🔧 Modo Debug: {'Ativado' if Config.DEBUG else 'Desativado'}")
    print("=" * 60)
    
    # Iniciar servidor Flask
    app.run(
        host=Config.API_HOST,
        port=Config.API_PORT,
        debug=Config.DEBUG
    )


# =============================================
# FIM DO ARQUIVO
# =============================================