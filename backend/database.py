# =============================================
# ARQUIVO: database.py
# Descrição: Gerenciador de conexões e operações com o banco de dados MySQL
# Autor: Desenvolvedor Web - São Paulo, SP
# Data: 2025-11-05
# =============================================

import mysql.connector
from mysql.connector import Error, pooling
import bcrypt
import re
from datetime import datetime
from config import Config

class Database:
    """
    Classe responsável por gerenciar todas as operações com o banco de dados.
    Implementa conexão com pool, operações CRUD e validações.
    """
    
    def __init__(self):
        """
        Inicializa o gerenciador de banco de dados e cria o pool de conexões.
        """
        self.config = Config()
        self.connection_pool = None
        self._criar_pool_conexao()
    
    def _criar_pool_conexao(self):
        """
        Cria um pool de conexões com o banco de dados MySQL.
        Pool de conexões melhora a performance ao reutilizar conexões.
        """
        try:
            self.connection_pool = pooling.MySQLConnectionPool(
                pool_name="ongsp_pool",
                pool_size=5,  # Número de conexões no pool
                pool_reset_session=True,
                host=self.config.DB_HOST,
                port=self.config.DB_PORT,
                database=self.config.DB_NAME,
                user=self.config.DB_USER,
                password=self.config.DB_PASSWORD,
                charset=self.config.DB_CHARSET
            )
            print("✓ Pool de conexões criado com sucesso!")
        except Error as e:
            print(f"✗ Erro ao criar pool de conexões: {e}")
            self.connection_pool = None
    
    def _obter_conexao(self):
        """
        Obtém uma conexão do pool de conexões.
        
        Returns:
            connection: Objeto de conexão MySQL ou None em caso de erro
        """
        try:
            if self.connection_pool:
                return self.connection_pool.get_connection()
            else:
                # Fallback: cria conexão direta se o pool falhar
                return mysql.connector.connect(
                    host=self.config.DB_HOST,
                    port=self.config.DB_PORT,
                    database=self.config.DB_NAME,
                    user=self.config.DB_USER,
                    password=self.config.DB_PASSWORD,
                    charset=self.config.DB_CHARSET
                )
        except Error as e:
            print(f"✗ Erro ao obter conexão: {e}")
            return None
    
    # =============================================
    # FUNÇÕES DE VALIDAÇÃO
    # =============================================
    
    def _validar_email(self, email):
        """
        Valida o formato do e-mail usando regex.
        
        Args:
            email (str): E-mail a ser validado
        
        Returns:
            bool: True se válido, False caso contrário
        """
        if not email or len(email) > 100:
            return False
        return re.match(self.config.EMAIL_REGEX, email) is not None
    
    def _validar_senha(self, senha):
        """
        Valida se a senha atende aos requisitos mínimos.
        
        Args:
            senha (str): Senha a ser validada
        
        Returns:
            bool: True se válida, False caso contrário
        """
        if not senha:
            return False
        return (len(senha) >= self.config.MIN_PASSWORD_LENGTH and 
                len(senha) <= self.config.MAX_PASSWORD_LENGTH)
    
    def _criptografar_senha(self, senha):
        """
        Criptografa a senha usando bcrypt.
        
        Args:
            senha (str): Senha em texto plano
        
        Returns:
            str: Senha criptografada
        """
        salt = bcrypt.gensalt(rounds=self.config.BCRYPT_ROUNDS)
        return bcrypt.hashpw(senha.encode('utf-8'), salt).decode('utf-8')
    
    def _verificar_senha(self, senha, hash_senha):
        """
        Verifica se a senha corresponde ao hash armazenado.
        
        Args:
            senha (str): Senha em texto plano
            hash_senha (str): Hash armazenado no banco
        
        Returns:
            bool: True se a senha está correta, False caso contrário
        """
        return bcrypt.checkpw(senha.encode('utf-8'), hash_senha.encode('utf-8'))
    
    # =============================================
    # OPERAÇÕES DE USUÁRIO
    # =============================================
    
    def cadastrar_usuario(self, dados):
        """
        Cadastra um novo usuário no banco de dados.
        
        Args:
            dados (dict): Dicionário com os dados do usuário
                - nome_completo (str)
                - email (str)
                - senha (str)
                - celular (str)
                - cidade (str)
                - endereco (str)
                - bairro (str)
                - tipo_usuario (str, opcional): 'usuario' ou 'admin'
        
        Returns:
            dict: {'sucesso': bool, 'mensagem': str, 'usuario_id': int ou None}
        """
        # Validar campos obrigatórios
        campos_obrigatorios = ['nome_completo', 'email', 'senha', 'celular', 
                              'cidade', 'endereco', 'bairro']
        for campo in campos_obrigatorios:
            if campo not in dados or not dados[campo]:
                return {
                    'sucesso': False,
                    'mensagem': self.config.MENSAGENS_ERRO['campos_obrigatorios'],
                    'usuario_id': None
                }
        
        # Validar e-mail
        if not self._validar_email(dados['email']):
            return {
                'sucesso': False,
                'mensagem': self.config.MENSAGENS_ERRO['email_invalido'],
                'usuario_id': None
            }
        
        # Validar senha
        if not self._validar_senha(dados['senha']):
            return {
                'sucesso': False,
                'mensagem': self.config.MENSAGENS_ERRO['senha_fraca'],
                'usuario_id': None
            }
        
        # Verificar se e-mail já existe
        if self.buscar_usuario_por_email(dados['email']):
            return {
                'sucesso': False,
                'mensagem': self.config.MENSAGENS_ERRO['email_existente'],
                'usuario_id': None
            }
        
        # Criptografar senha
        senha_hash = self._criptografar_senha(dados['senha'])
        
        # Definir tipo de usuário (padrão: 'usuario')
        tipo_usuario = dados.get('tipo_usuario', 'usuario')
        
        # Inserir no banco de dados
        conexao = self._obter_conexao()
        if not conexao:
            return {
                'sucesso': False,
                'mensagem': self.config.MENSAGENS_ERRO['erro_servidor'],
                'usuario_id': None
            }
        
        try:
            cursor = conexao.cursor()
            query = """
                INSERT INTO usuarios 
                (nome_completo, email, senha, celular, cidade, endereco, bairro, tipo_usuario)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            valores = (
                dados['nome_completo'],
                dados['email'],
                senha_hash,
                dados['celular'],
                dados['cidade'],
                dados['endereco'],
                dados['bairro'],
                tipo_usuario
            )
            
            cursor.execute(query, valores)
            conexao.commit()
            usuario_id = cursor.lastrowid
            
            cursor.close()
            conexao.close()
            
            return {
                'sucesso': True,
                'mensagem': self.config.MENSAGENS_SUCESSO['cadastro_realizado'],
                'usuario_id': usuario_id
            }
            
        except Error as e:
            print(f"✗ Erro ao cadastrar usuário: {e}")
            if conexao.is_connected():
                conexao.rollback()
                conexao.close()
            return {
                'sucesso': False,
                'mensagem': self.config.MENSAGENS_ERRO['erro_servidor'],
                'usuario_id': None
            }
    
    def buscar_usuario_por_email(self, email):
        """
        Busca um usuário pelo e-mail.
        
        Args:
            email (str): E-mail do usuário
        
        Returns:
            dict ou None: Dados do usuário ou None se não encontrado
        """
        conexao = self._obter_conexao()
        if not conexao:
            return None
        
        try:
            cursor = conexao.cursor(dictionary=True)
            query = "SELECT * FROM usuarios WHERE email = %s"
            cursor.execute(query, (email,))
            usuario = cursor.fetchone()
            
            cursor.close()
            conexao.close()
            
            return usuario
            
        except Error as e:
            print(f"✗ Erro ao buscar usuário: {e}")
            if conexao.is_connected():
                conexao.close()
            return None
    
    def buscar_usuario_por_id(self, usuario_id):
        """
        Busca um usuário pelo ID.
        
        Args:
            usuario_id (int): ID do usuário
        
        Returns:
            dict ou None: Dados do usuário (sem a senha) ou None se não encontrado
        """
        conexao = self._obter_conexao()
        if not conexao:
            return None
        
        try:
            cursor = conexao.cursor(dictionary=True)
            query = """
                SELECT id, nome_completo, email, celular, cidade, 
                       endereco, bairro, ong, tipo_usuario, data_cadastro 
                FROM usuarios WHERE id = %s
            """
            cursor.execute(query, (usuario_id,))
            usuario = cursor.fetchone()
            
            cursor.close()
            conexao.close()
            
            return usuario
            
        except Error as e:
            print(f"✗ Erro ao buscar usuário por ID: {e}")
            if conexao.is_connected():
                conexao.close()
            return None
    
    def realizar_login(self, email, senha):
        """
        Realiza o login de um usuário verificando e-mail e senha.
        
        Args:
            email (str): E-mail do usuário
            senha (str): Senha do usuário
        
        Returns:
            dict: {'sucesso': bool, 'mensagem': str, 'usuario': dict ou None}
        """
        # Buscar usuário pelo e-mail
        usuario = self.buscar_usuario_por_email(email)
        
        if not usuario:
            return {
                'sucesso': False,
                'mensagem': self.config.MENSAGENS_ERRO['credenciais_invalidas'],
                'usuario': None
            }
        
        # Verificar senha
        if not self._verificar_senha(senha, usuario['senha']):
            return {
                'sucesso': False,
                'mensagem': self.config.MENSAGENS_ERRO['credenciais_invalidas'],
                'usuario': None
            }
        
        # Remover a senha do retorno por segurança
        del usuario['senha']
        
        return {
            'sucesso': True,
            'mensagem': self.config.MENSAGENS_SUCESSO['login_realizado'],
            'usuario': usuario
        }
    
    def atualizar_dados_usuario(self, usuario_id, dados):
        """
        Atualiza os dados de um usuário existente.
        
        Args:
            usuario_id (int): ID do usuário
            dados (dict): Dicionário com os campos a serem atualizados
        
        Returns:
            dict: {'sucesso': bool, 'mensagem': str}
        """
        # Verificar se usuário existe
        if not self.buscar_usuario_por_id(usuario_id):
            return {
                'sucesso': False,
                'mensagem': self.config.MENSAGENS_ERRO['usuario_nao_encontrado']
            }
        
        # Campos permitidos para atualização
        campos_permitidos = ['nome_completo', 'email', 'senha', 'celular', 
                            'cidade', 'endereco', 'bairro', 'ong']
        
        # Filtrar apenas campos permitidos
        dados_atualizacao = {k: v for k, v in dados.items() if k in campos_permitidos}
        
        if not dados_atualizacao:
            return {
                'sucesso': False,
                'mensagem': 'Nenhum campo válido para atualização.'
            }
        
        # Validações específicas
        if 'email' in dados_atualizacao:
            if not self._validar_email(dados_atualizacao['email']):
                return {
                    'sucesso': False,
                    'mensagem': self.config.MENSAGENS_ERRO['email_invalido']
                }
            # Verificar se o novo e-mail já está em uso por outro usuário
            usuario_existente = self.buscar_usuario_por_email(dados_atualizacao['email'])
            if usuario_existente and usuario_existente['id'] != usuario_id:
                return {
                    'sucesso': False,
                    'mensagem': self.config.MENSAGENS_ERRO['email_existente']
                }
        
        if 'senha' in dados_atualizacao:
            if not self._validar_senha(dados_atualizacao['senha']):
                return {
                    'sucesso': False,
                    'mensagem': self.config.MENSAGENS_ERRO['senha_fraca']
                }
            # Criptografar nova senha
            dados_atualizacao['senha'] = self._criptografar_senha(dados_atualizacao['senha'])
        
        if 'ong' in dados_atualizacao and dados_atualizacao['ong']:
            if dados_atualizacao['ong'] not in self.config.TIPOS_ONG_PERMITIDOS:
                return {
                    'sucesso': False,
                    'mensagem': self.config.MENSAGENS_ERRO['ong_invalida']
                }
        
        # Construir query de atualização dinamicamente
        campos = ', '.join([f"{k} = %s" for k in dados_atualizacao.keys()])
        valores = list(dados_atualizacao.values())
        valores.append(usuario_id)
        
        conexao = self._obter_conexao()
        if not conexao:
            return {
                'sucesso': False,
                'mensagem': self.config.MENSAGENS_ERRO['erro_servidor']
            }
        
        try:
            cursor = conexao.cursor()
            query = f"UPDATE usuarios SET {campos} WHERE id = %s"
            cursor.execute(query, valores)
            conexao.commit()
            
            cursor.close()
            conexao.close()
            
            return {
                'sucesso': True,
                'mensagem': self.config.MENSAGENS_SUCESSO['dados_atualizados']
            }
            
        except Error as e:
            print(f"✗ Erro ao atualizar usuário: {e}")
            if conexao.is_connected():
                conexao.rollback()
                conexao.close()
            return {
                'sucesso': False,
                'mensagem': self.config.MENSAGENS_ERRO['erro_servidor']
            }
    
    def inscrever_em_ong(self, usuario_id, tipo_ong):
        """
        Inscreve um usuário em uma ONG específica.
        
        Args:
            usuario_id (int): ID do usuário
            tipo_ong (str): Tipo da ONG ('Ong Ambiental', 'Ong Educacional', 'Ong Saúde')
        
        Returns:
            dict: {'sucesso': bool, 'mensagem': str}
        """
        if tipo_ong not in self.config.TIPOS_ONG_PERMITIDOS:
            return {
                'sucesso': False,
                'mensagem': self.config.MENSAGENS_ERRO['ong_invalida']
            }
        
        return self.atualizar_dados_usuario(usuario_id, {'ong': tipo_ong})
    
    def listar_todos_usuarios(self, filtros=None):
        """
        Lista todos os usuários cadastrados (exceto administradores).
        
        Args:
            filtros (dict, opcional): Filtros para a busca
                - nome: busca por nome parcial
                - cidade: filtra por cidade
                - ong: filtra por tipo de ONG
        
        Returns:
            list: Lista de usuários
        """
        conexao = self._obter_conexao()
        if not conexao:
            return []
        
        try:
            cursor = conexao.cursor(dictionary=True)
            
            # Query base
            query = """
                SELECT id, nome_completo, email, celular, cidade, 
                       endereco, bairro, ong, data_cadastro
                FROM usuarios 
                WHERE tipo_usuario = 'usuario'
            """
            params = []
            
            # Aplicar filtros se fornecidos
            if filtros:
                if 'nome' in filtros and filtros['nome']:
                    query += " AND nome_completo LIKE %s"
                    params.append(f"%{filtros['nome']}%")
                
                if 'cidade' in filtros and filtros['cidade']:
                    query += " AND cidade = %s"
                    params.append(filtros['cidade'])
                
                if 'ong' in filtros and filtros['ong']:
                    query += " AND ong = %s"
                    params.append(filtros['ong'])
            
            query += " ORDER BY nome_completo"
            
            cursor.execute(query, params)
            usuarios = cursor.fetchall()
            
            cursor.close()
            conexao.close()
            
            return usuarios
            
        except Error as e:
            print(f"✗ Erro ao listar usuários: {e}")
            if conexao.is_connected():
                conexao.close()
            return []
    
    # =============================================
    # FUNÇÃO AUXILIAR PARA CRIAR ADMIN INICIAL
    # =============================================
    
    def criar_admin_inicial(self):
        """
        Cria um usuário administrador inicial se não existir.
        Credenciais padrão:
            E-mail: admin@ongsp.com.br
            Senha: Admin@123
        """
        email_admin = 'admin@ongsp.com.br'
        
        # Verificar se já existe
        if self.buscar_usuario_por_email(email_admin):
            print("ℹ Usuário administrador já existe.")
            return
        
        # Criar admin
        dados_admin = {
            'nome_completo': 'Administrador',
            'email': email_admin,
            'senha': 'Admin@123',
            'celular': '(11) 99999-9999',
            'cidade': 'São Paulo',
            'endereco': 'Av. Paulista, 1000',
            'bairro': 'Bela Vista',
            'tipo_usuario': 'admin'
        }
        
        resultado = self.cadastrar_usuario(dados_admin)
        if resultado['sucesso']:
            print(f"✓ Administrador criado com sucesso! E-mail: {email_admin} | Senha: Admin@123")
        else:
            print(f"✗ Erro ao criar administrador: {resultado['mensagem']}")


# =============================================
# FIM DO ARQUIVO
# =============================================