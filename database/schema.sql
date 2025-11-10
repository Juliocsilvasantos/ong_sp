-- =============================================
-- DATABASE: ONG-SP
-- Descrição: Banco de dados completo para gerenciamento de ONGs e voluntários
-- Autor: Desenvolvedor Web - São Paulo, SP
-- Data: 2025-11-07
-- =============================================

-- Criar o banco de dados
CREATE DATABASE IF NOT EXISTS ongsp_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Usar o banco de dados
USE ongsp_db;

-- Deletar tabela se já existir (para garantir recriação limpa)
DROP TABLE IF EXISTS usuarios;

-- =============================================
-- TABELA: usuarios
-- Descrição: Armazena todos os dados dos usuários cadastrados no sistema
-- =============================================
CREATE TABLE usuarios (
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
    INDEX idx_tipo_usuario (tipo_usuario),
    INDEX idx_cidade (cidade)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Tabela principal de usuários do sistema';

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
WHERE tipo_usuario = 'usuario'
ORDER BY nome_completo;

-- View para estatísticas de ONGs
CREATE OR REPLACE VIEW vw_estatisticas_ongs AS
SELECT 
    COALESCE(ong, 'Não inscrito') AS tipo_ong,
    COUNT(*) AS total_inscritos,
    COUNT(DISTINCT cidade) AS total_cidades
FROM usuarios
WHERE tipo_usuario = 'usuario'
GROUP BY ong;

-- View para usuários por cidade
CREATE OR REPLACE VIEW vw_usuarios_por_cidade AS
SELECT 
    cidade,
    COUNT(*) AS total_usuarios,
    SUM(CASE WHEN ong = 'Ong Ambiental' THEN 1 ELSE 0 END) AS total_ambiental,
    SUM(CASE WHEN ong = 'Ong Educacional' THEN 1 ELSE 0 END) AS total_educacional,
    SUM(CASE WHEN ong = 'Ong Saúde' THEN 1 ELSE 0 END) AS total_saude
FROM usuarios
WHERE tipo_usuario = 'usuario'
GROUP BY cidade
ORDER BY total_usuarios DESC;

-- =============================================
-- STORED PROCEDURES (PROCEDIMENTOS ARMAZENADOS)
-- =============================================

-- Procedure para buscar usuário por e-mail
DELIMITER //
CREATE PROCEDURE sp_buscar_usuario_por_email(IN p_email VARCHAR(100))
BEGIN
    SELECT * FROM usuarios WHERE email = p_email;
END//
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
END//
DELIMITER ;

-- Procedure para contar usuários por tipo de ONG
DELIMITER //
CREATE PROCEDURE sp_contar_por_ong()
BEGIN
    SELECT 
        COALESCE(ong, 'Não inscrito') AS tipo_ong,
        COUNT(*) AS total
    FROM usuarios
    WHERE tipo_usuario = 'usuario'
    GROUP BY ong
    ORDER BY total DESC;
END//
DELIMITER ;

-- Procedure para buscar usuários por cidade
DELIMITER //
CREATE PROCEDURE sp_buscar_por_cidade(IN p_cidade VARCHAR(100))
BEGIN
    SELECT 
        id,
        nome_completo,
        email,
        celular,
        cidade,
        endereco,
        bairro,
        ong
    FROM usuarios
    WHERE cidade LIKE CONCAT('%', p_cidade, '%')
    AND tipo_usuario = 'usuario'
    ORDER BY nome_completo;
END//
DELIMITER ;

-- =============================================
-- TRIGGERS (GATILHOS AUTOMÁTICOS)
-- =============================================

-- Trigger para validar formato de e-mail antes de inserir
DELIMITER //
CREATE TRIGGER trg_validar_email_insert
BEFORE INSERT ON usuarios
FOR EACH ROW
BEGIN
    IF NEW.email NOT REGEXP '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Formato de e-mail inválido';
    END IF;
END//
DELIMITER ;

-- Trigger para validar formato de e-mail antes de atualizar
DELIMITER //
CREATE TRIGGER trg_validar_email_update
BEFORE UPDATE ON usuarios
FOR EACH ROW
BEGIN
    IF NEW.email NOT REGEXP '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Formato de e-mail inválido';
    END IF;
END//
DELIMITER ;

-- Trigger para validar tipo de ONG antes de inserir
DELIMITER //
CREATE TRIGGER trg_validar_ong_insert
BEFORE INSERT ON usuarios
FOR EACH ROW
BEGIN
    IF NEW.ong IS NOT NULL AND NEW.ong NOT IN ('Ong Ambiental', 'Ong Educacional', 'Ong Saúde') THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Tipo de ONG inválido. Use: Ong Ambiental, Ong Educacional ou Ong Saúde';
    END IF;
END//
DELIMITER ;

-- Trigger para validar tipo de ONG antes de atualizar
DELIMITER //
CREATE TRIGGER trg_validar_ong_update
BEFORE UPDATE ON usuarios
FOR EACH ROW
BEGIN
    IF NEW.ong IS NOT NULL AND NEW.ong NOT IN ('Ong Ambiental', 'Ong Educacional', 'Ong Saúde') THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Tipo de ONG inválido. Use: Ong Ambiental, Ong Educacional ou Ong Saúde';
    END IF;
END//
DELIMITER ;

-- =============================================
-- DADOS DE TESTE (OPCIONAL)
-- =============================================

-- Inserir alguns usuários de exemplo (OPCIONAL - pode comentar se não quiser)
-- NOTA: As senhas serão criadas pela API, este é apenas exemplo de estrutura

-- INSERT INTO usuarios (nome_completo, email, senha, celular, cidade, endereco, bairro, tipo_usuario) 
-- VALUES ('Administrador', 'admin@ongsp.com.br', 'HASH_SENHA_AQUI', '11987654321', 'São Paulo', 'Av. Paulista, 1000', 'Bela Vista', 'admin');

-- =============================================
-- VERIFICAÇÕES E INFORMAÇÕES
-- =============================================

-- Mostrar estrutura da tabela criada
DESCRIBE usuarios;

-- Mostrar todas as tabelas do banco
SHOW TABLES;

-- Mostrar todas as views criadas
SHOW FULL TABLES WHERE TABLE_TYPE LIKE 'VIEW';

-- Mostrar todos os procedimentos criados
SHOW PROCEDURE STATUS WHERE Db = 'ongsp_db';

-- Mostrar todos os triggers criados
SHOW TRIGGERS FROM ongsp_db;

-- Mensagem de sucesso
SELECT '✓ Banco de dados ONG-SP criado com sucesso!' AS Status,
       'Tabela usuarios criada' AS Tabela,
       '4 Views criadas' AS Views,
       '4 Stored Procedures criadas' AS Procedures,
       '4 Triggers criados' AS Triggers;

-- =============================================
-- COMANDOS ÚTEIS PARA CONSULTAS
-- =============================================

-- Para ver todos os usuários comuns:
-- SELECT * FROM vw_usuarios_comuns;

-- Para ver estatísticas das ONGs:
-- SELECT * FROM vw_estatisticas_ongs;

-- Para ver usuários por cidade:
-- SELECT * FROM vw_usuarios_por_cidade;

-- Para usar as procedures:
-- CALL sp_listar_usuarios();
-- CALL sp_buscar_usuario_por_email('email@exemplo.com');
-- CALL sp_contar_por_ong();
-- CALL sp_buscar_por_cidade('São Paulo');

-- =============================================
-- FIM DO SCRIPT
-- =============================================