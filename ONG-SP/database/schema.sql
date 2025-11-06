-- =============================================
-- DATABASE: ONG-SP
-- Descrição: Banco de dados para gerenciamento de ONGs e voluntários
-- Autor: Desenvolvedor Web - São Paulo, SP
-- Data: 2025-11-05
-- =============================================

-- Criar o banco de dados
CREATE DATABASE IF NOT EXISTS ongsp_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ongsp_db;

-- =============================================
-- TABELA: usuarios
-- Descrição: Armazena todos os dados dos usuários cadastrados
-- =============================================
CREATE TABLE IF NOT EXISTS usuarios (
    -- ID único do usuário (chave primária, auto incremento)
    id INT AUTO_INCREMENT PRIMARY KEY,
    
    -- Dados pessoais obrigatórios
    nome_completo VARCHAR(150) NOT NULL COMMENT 'Nome completo do usuário',
    email VARCHAR(100) NOT NULL UNIQUE COMMENT 'E-mail único para login',
    senha VARCHAR(255) NOT NULL COMMENT 'Senha criptografada do usuário',
    celular VARCHAR(15) NOT NULL COMMENT 'Número de celular com DDD',
    
    -- Dados de endereço obrigatórios
    cidade VARCHAR(100) NOT NULL COMMENT 'Cidade de residência',
    endereco VARCHAR(200) NOT NULL COMMENT 'Endereço completo (rua e número)',
    bairro VARCHAR(100) NOT NULL COMMENT 'Bairro de residência',
    
    -- Tipo de ONG escolhida (pode ser NULL até o usuário se inscrever)
    ong VARCHAR(50) DEFAULT NULL COMMENT 'Tipo de ONG: Ambiental, Educacional ou Saúde',
    
    -- Tipo de usuário (normal ou administrador)
    tipo_usuario ENUM('usuario', 'admin') DEFAULT 'usuario' COMMENT 'Define se é usuário comum ou administrador',
    
    -- Controle de datas
    data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Data e hora do cadastro',
    ultima_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Data da última atualização dos dados',
    
    -- Índices para melhorar performance de busca
    INDEX idx_email (email),
    INDEX idx_ong (ong),
    INDEX idx_tipo_usuario (tipo_usuario)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Tabela principal de usuários do sistema';

-- =============================================
-- INSERIR USUÁRIO ADMINISTRADOR PADRÃO
-- Login: admin@ongsp.com.br
-- Senha: Admin@123 (será criptografada pela API)
-- =============================================
-- NOTA: A senha será inserida via API para garantir criptografia adequada
-- Este INSERT é apenas para referência da estrutura

-- =============================================
-- CONSTRAINTS E VALIDAÇÕES
-- =============================================

-- Constraint para garantir que o campo 'ong' só aceite valores específicos
ALTER TABLE usuarios 
ADD CONSTRAINT chk_ong 
CHECK (ong IN ('Ong Ambiental', 'Ong Educacional', 'Ong Saúde') OR ong IS NULL);

-- =============================================
-- VIEWS ÚTEIS PARA CONSULTAS
-- =============================================

-- View para listar apenas usuários comuns (não administradores)
CREATE OR REPLACE VIEW vw_usuarios_comuns AS
SELECT 
    id,
    nome_completo,
    email,
    celular,
    cidade,
    endereco,
    bairro,
    ong,
    data_cadastro
FROM usuarios
WHERE tipo_usuario = 'usuario';

-- View para estatísticas de ONGs
CREATE OR REPLACE VIEW vw_estatisticas_ongs AS
SELECT 
    ong,
    COUNT(*) as total_inscritos,
    COUNT(DISTINCT cidade) as total_cidades
FROM usuarios
WHERE ong IS NOT NULL AND tipo_usuario = 'usuario'
GROUP BY ong;

-- =============================================
-- TRIGGERS PARA AUDITORIA
-- =============================================

-- Trigger para validar formato de e-mail antes de inserir
DELIMITER //
CREATE TRIGGER trg_validar_email_insert
BEFORE INSERT ON usuarios
FOR EACH ROW
BEGIN
    IF NEW.email NOT REGEXP '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Formato de e-mail inválido';
    END IF;
END;//
DELIMITER ;

-- Trigger para validar formato de e-mail antes de atualizar
DELIMITER //
CREATE TRIGGER trg_validar_email_update
BEFORE UPDATE ON usuarios
FOR EACH ROW
BEGIN
    IF NEW.email NOT REGEXP '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Formato de e-mail inválido';
    END IF;
END;//
DELIMITER ;

-- =============================================
-- PROCEDURES ÚTEIS
-- =============================================

-- Procedure para buscar usuário por e-mail
DELIMITER //
CREATE PROCEDURE sp_buscar_usuario_por_email(IN p_email VARCHAR(100))
BEGIN
    SELECT * FROM usuarios WHERE email = p_email;
END;//
DELIMITER ;

-- Procedure para listar todos os usuários (exceto admins)
DELIMITER //
CREATE PROCEDURE sp_listar_usuarios()
BEGIN
    SELECT 
        id,
        nome_completo,
        email,
        celular,
        cidade,
        endereco,
        bairro,
        ong,
        data_cadastro
    FROM usuarios
    WHERE tipo_usuario = 'usuario'
    ORDER BY nome_completo;
END;//
DELIMITER ;

-- =============================================
-- DADOS INICIAIS DE TESTE
-- =============================================

-- Inserir usuário administrador
-- NOTA: Execute este INSERT manualmente após configurar a API
-- ou use o endpoint de criação de usuário admin da API

-- Exemplos de usuários para teste (senha padrão: Teste@123)
-- INSERT INTO usuarios (nome_completo, email, senha, celular, cidade, endereco, bairro, tipo_usuario) 
-- VALUES ('Administrador', 'admin@ongsp.com.br', 'HASH_DA_SENHA', '11987654321', 'São Paulo', 'Av. Paulista, 1000', 'Bela Vista', 'admin');

-- =============================================
-- FIM DO SCRIPT
-- =============================================