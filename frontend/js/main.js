// =============================================
// ARQUIVO: main.js
// Descrição: JavaScript principal compartilhado por todas as páginas
// Autor: Desenvolvedor Web - São Paulo, SP
// Data: 2025-11-05
// =============================================

// =============================================
// CONFIGURAÇÕES GLOBAIS
// =============================================

/**
 * URL base da API
 * Certifique-se de que a API Python está rodando neste endereço
 */
const API_URL = 'http://127.0.0.1:5000/api';

/**
 * Opções padrão para requisições fetch
 * Inclui credenciais para manter a sessão
 */
const FETCH_OPTIONS = {
    credentials: 'include',  // Importante para manter a sessão (cookies)
    headers: {
        'Content-Type': 'application/json'
    }
};


// =============================================
// FUNÇÕES DE REQUISIÇÃO À API
// =============================================

/**
 * Verifica se o usuário está logado
 * 
 * @returns {Promise<Object>} Objeto com 'logado' (boolean) e 'usuario' (object ou null)
 */
async function verificarSessao() {
    try {
        const response = await fetch(`${API_URL}/verificar-sessao`, {
            ...FETCH_OPTIONS,
            method: 'GET'
        });
        
        const data = await response.json();
        return data;
    } catch (erro) {
        console.error('Erro ao verificar sessão:', erro);
        return { logado: false, usuario: null };
    }
}

/**
 * Realiza o cadastro de um novo usuário
 * 
 * @param {Object} dados - Dados do usuário (nome_completo, email, senha, celular, cidade, endereco, bairro)
 * @returns {Promise<Object>} Resposta da API com sucesso/erro
 */
async function cadastrarUsuario(dados) {
    try {
        const response = await fetch(`${API_URL}/cadastro`, {
            ...FETCH_OPTIONS,
            method: 'POST',
            body: JSON.stringify(dados)
        });
        
        const data = await response.json();
        return data;
    } catch (erro) {
        console.error('Erro ao cadastrar usuário:', erro);
        return { sucesso: false, mensagem: 'Erro ao conectar com o servidor.' };
    }
}

/**
 * Realiza o login do usuário
 * 
 * @param {string} email - E-mail do usuário
 * @param {string} senha - Senha do usuário
 * @returns {Promise<Object>} Resposta da API com sucesso/erro e dados do usuário
 */
async function realizarLogin(email, senha) {
    try {
        const response = await fetch(`${API_URL}/login`, {
            ...FETCH_OPTIONS,
            method: 'POST',
            body: JSON.stringify({ email, senha })
        });
        
        const data = await response.json();
        return data;
    } catch (erro) {
        console.error('Erro ao fazer login:', erro);
        return { sucesso: false, mensagem: 'Erro ao conectar com o servidor.' };
    }
}

/**
 * Realiza o logout do usuário
 * 
 * @returns {Promise<Object>} Resposta da API com sucesso/erro
 */
async function realizarLogout() {
    try {
        const response = await fetch(`${API_URL}/logout`, {
            ...FETCH_OPTIONS,
            method: 'POST'
        });
        
        const data = await response.json();
        return data;
    } catch (erro) {
        console.error('Erro ao fazer logout:', erro);
        return { sucesso: false, mensagem: 'Erro ao conectar com o servidor.' };
    }
}

/**
 * Obtém os dados do usuário logado
 * 
 * @returns {Promise<Object>} Dados do usuário ou erro
 */
async function obterDadosUsuario() {
    try {
        const response = await fetch(`${API_URL}/usuario/dados`, {
            ...FETCH_OPTIONS,
            method: 'GET'
        });
        
        const data = await response.json();
        return data;
    } catch (erro) {
        console.error('Erro ao obter dados do usuário:', erro);
        return { sucesso: false, mensagem: 'Erro ao conectar com o servidor.' };
    }
}

/**
 * Atualiza os dados do usuário logado
 * 
 * @param {Object} dados - Dados a serem atualizados
 * @returns {Promise<Object>} Resposta da API com sucesso/erro
 */
async function atualizarDadosUsuario(dados) {
    try {
        const response = await fetch(`${API_URL}/usuario/atualizar`, {
            ...FETCH_OPTIONS,
            method: 'PUT',
            body: JSON.stringify(dados)
        });
        
        const data = await response.json();
        return data;
    } catch (erro) {
        console.error('Erro ao atualizar dados:', erro);
        return { sucesso: false, mensagem: 'Erro ao conectar com o servidor.' };
    }
}

/**
 * Inscreve o usuário em uma ONG
 * 
 * @param {string} tipoOng - Tipo da ONG ('Ong Ambiental', 'Ong Educacional' ou 'Ong Saúde')
 * @returns {Promise<Object>} Resposta da API com sucesso/erro
 */
async function inscreverEmOng(tipoOng) {
    try {
        const response = await fetch(`${API_URL}/usuario/inscrever-ong`, {
            ...FETCH_OPTIONS,
            method: 'POST',
            body: JSON.stringify({ tipo_ong: tipoOng })
        });
        
        const data = await response.json();
        return data;
    } catch (erro) {
        console.error('Erro ao inscrever em ONG:', erro);
        return { sucesso: false, mensagem: 'Erro ao conectar com o servidor.' };
    }
}

/**
 * Lista todos os usuários (apenas para administradores)
 * 
 * @param {Object} filtros - Filtros opcionais (nome, cidade, ong)
 * @returns {Promise<Object>} Lista de usuários ou erro
 */
async function listarUsuarios(filtros = {}) {
    try {
        // Construir query string com filtros
        const params = new URLSearchParams();
        if (filtros.nome) params.append('nome', filtros.nome);
        if (filtros.cidade) params.append('cidade', filtros.cidade);
        if (filtros.ong) params.append('ong', filtros.ong);
        
        const queryString = params.toString();
        const url = `${API_URL}/admin/usuarios${queryString ? '?' + queryString : ''}`;
        
        const response = await fetch(url, {
            ...FETCH_OPTIONS,
            method: 'GET'
        });
        
        const data = await response.json();
        return data;
    } catch (erro) {
        console.error('Erro ao listar usuários:', erro);
        return { sucesso: false, mensagem: 'Erro ao conectar com o servidor.' };
    }
}


// =============================================
// FUNÇÕES DE INTERFACE (UI)
// =============================================

/**
 * Exibe uma mensagem de alerta na página
 * 
 * @param {string} mensagem - Texto da mensagem
 * @param {string} tipo - Tipo do alerta ('success', 'error', 'warning', 'info')
 * @param {string} containerId - ID do elemento onde exibir o alerta
 */
function exibirAlerta(mensagem, tipo = 'info', containerId = 'alertContainer') {
    const container = document.getElementById(containerId);
    
    if (!container) {
        console.error(`Container '${containerId}' não encontrado.`);
        return;
    }
    
    // Criar elemento de alerta
    const alerta = document.createElement('div');
    alerta.className = `alert alert-${tipo}`;
    alerta.textContent = mensagem;
    
    // Limpar alertas anteriores
    container.innerHTML = '';
    
    // Adicionar novo alerta
    container.appendChild(alerta);
    
    // Rolar para o alerta
    alerta.scrollIntoView({ behavior: 'smooth', block: 'center' });
    
    // Remover automaticamente após 5 segundos
    setTimeout(() => {
        alerta.remove();
    }, 5000);
}

/**
 * Exibe um modal de confirmação
 * 
 * @param {string} titulo - Título do modal
 * @param {string} mensagem - Mensagem do modal
 * @param {Function} callbackSim - Função a executar ao clicar em "Sim"
 * @param {Function} callbackNao - Função a executar ao clicar em "Não"
 */
function exibirModalConfirmacao(titulo, mensagem, callbackSim, callbackNao = null) {
    // Criar overlay
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay ativo';
    overlay.id = 'modalOverlay';
    
    // Criar modal
    const modal = document.createElement('div');
    modal.className = 'modal ativo';
    modal.id = 'modalConfirmacao';
    modal.innerHTML = `
        <h2 class="modal-title">${titulo}</h2>
        <p>${mensagem}</p>
        <div class="modal-buttons">
            <button class="btn btn-primary" id="btnModalSim">Sim</button>
            <button class="btn btn-secondary" id="btnModalNao">Não</button>
        </div>
    `;
    
    // Adicionar ao body
    document.body.appendChild(overlay);
    document.body.appendChild(modal);
    
    // Função para fechar o modal
    const fecharModal = () => {
        overlay.remove();
        modal.remove();
    };
    
    // Event listeners
    document.getElementById('btnModalSim').addEventListener('click', () => {
        fecharModal();
        if (callbackSim) callbackSim();
    });
    
    document.getElementById('btnModalNao').addEventListener('click', () => {
        fecharModal();
        if (callbackNao) callbackNao();
    });
    
    overlay.addEventListener('click', fecharModal);
}

/**
 * Ativa/desativa o estado de loading em um botão
 * 
 * @param {HTMLElement} botao - Elemento do botão
 * @param {boolean} ativo - Se true, ativa o loading. Se false, desativa.
 */
function toggleLoadingButton(botao, ativo) {
    if (ativo) {
        botao.disabled = true;
        botao.dataset.textoOriginal = botao.textContent;
        botao.innerHTML = '<span class="loading"></span> Carregando...';
    } else {
        botao.disabled = false;
        botao.textContent = botao.dataset.textoOriginal || botao.textContent;
    }
}


// =============================================
// FUNÇÕES DE NAVEGAÇÃO E MENU
// =============================================

/**
 * Atualiza o menu de navegação baseado no estado de login
 */
async function atualizarMenu() {
    const sessao = await verificarSessao();
    
    // Elementos do menu
    const btnLoginHeader = document.getElementById('btnLoginHeader');
    const linkAdmin = document.getElementById('linkAdmin');
    const linkDadosPessoais = document.getElementById('linkDadosPessoais');
    
    if (sessao.logado) {
        // Usuário está logado
        if (btnLoginHeader) {
            btnLoginHeader.textContent = '🚪 Sair';
            btnLoginHeader.href = '#';
            btnLoginHeader.addEventListener('click', async (e) => {
                e.preventDefault();
                const resultado = await realizarLogout();
                if (resultado.sucesso) {
                    window.location.href = 'index.html';
                }
            });
        }
        
        // Mostrar link de dados pessoais
        if (linkDadosPessoais) {
            linkDadosPessoais.style.display = 'block';
        }
        
        // Mostrar link de admin se for administrador
        if (linkAdmin && sessao.usuario.tipo_usuario === 'admin') {
            linkAdmin.style.display = 'block';
        }
    } else {
        // Usuário não está logado
        if (btnLoginHeader) {
            btnLoginHeader.textContent = 'Entrar';
            btnLoginHeader.href = 'login.html';
        }
        
        // Esconder links protegidos
        if (linkDadosPessoais) {
            linkDadosPessoais.style.display = 'none';
        }
        
        if (linkAdmin) {
            linkAdmin.style.display = 'none';
        }
    }
}

/**
 * Protege uma página que requer login
 * Redireciona para login se o usuário não estiver autenticado
 */
async function protegerPagina() {
    const sessao = await verificarSessao();
    
    if (!sessao.logado) {
        alert('Você precisa estar logado para acessar esta página.');
        window.location.href = 'login.html';
    }
}

/**
 * Protege uma página que requer permissão de administrador
 * Redireciona se o usuário não for admin
 */
async function protegerPaginaAdmin() {
    const sessao = await verificarSessao();
    
    if (!sessao.logado) {
        alert('Você precisa estar logado para acessar esta página.');
        window.location.href = 'login.html';
        return;
    }
    
    if (sessao.usuario.tipo_usuario !== 'admin') {
        alert('Apenas administradores podem acessar esta página.');
        window.location.href = 'index.html';
    }
}


// =============================================
// FUNÇÕES DE VALIDAÇÃO
// =============================================

/**
 * Valida um endereço de e-mail
 * 
 * @param {string} email - E-mail a ser validado
 * @returns {boolean} True se válido, false caso contrário
 */
function validarEmail(email) {
    const regex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return regex.test(email);
}

/**
 * Valida a força de uma senha
 * 
 * @param {string} senha - Senha a ser validada
 * @returns {Object} {valida: boolean, mensagem: string}
 */
function validarSenha(senha) {
    if (!senha || senha.length < 6) {
        return {
            valida: false,
            mensagem: 'A senha deve ter no mínimo 6 caracteres.'
        };
    }
    
    return {
        valida: true,
        mensagem: 'Senha válida.'
    };
}

/**
 * Valida um número de celular brasileiro
 * 
 * @param {string} celular - Número de celular
 * @returns {boolean} True se válido, false caso contrário
 */
function validarCelular(celular) {
    // Remove caracteres não numéricos
    const apenasNumeros = celular.replace(/\D/g, '');
    
    // Verifica se tem 10 ou 11 dígitos (DDD + número)
    return apenasNumeros.length === 10 || apenasNumeros.length === 11;
}

/**
 * Formata um número de celular para o padrão (XX) XXXXX-XXXX
 * 
 * @param {string} celular - Número de celular
 * @returns {string} Celular formatado
 */
function formatarCelular(celular) {
    const apenasNumeros = celular.replace(/\D/g, '');
    
    if (apenasNumeros.length === 11) {
        return `(${apenasNumeros.substring(0,2)}) ${apenasNumeros.substring(2,7)}-${apenasNumeros.substring(7)}`;
    } else if (apenasNumeros.length === 10) {
        return `(${apenasNumeros.substring(0,2)}) ${apenasNumeros.substring(2,6)}-${apenasNumeros.substring(6)}`;
    }
    
    return celular;
}


// =============================================
// INICIALIZAÇÃO GLOBAL
// =============================================

/**
 * Função executada quando o DOM está completamente carregado
 * Configura funcionalidades globais de todas as páginas
 */
document.addEventListener('DOMContentLoaded', () => {
    // Atualizar menu de navegação
    atualizarMenu();
    
    // Configurar menu mobile (hambúrguer)
    const menuToggle = document.getElementById('menuToggle');
    const menuNav = document.getElementById('menuNav');
    
    if (menuToggle && menuNav) {
        menuToggle.addEventListener('click', () => {
            menuNav.classList.toggle('ativo');
        });
    }
    
    // Adicionar formatação automática de celular em campos de telefone
    const camposCelular = document.querySelectorAll('input[type="tel"]');
    camposCelular.forEach(campo => {
        campo.addEventListener('blur', (e) => {
            e.target.value = formatarCelular(e.target.value);
        });
    });
    
    // Log de inicialização (apenas em desenvolvimento)
    console.log('✅ ONG-SP: JavaScript carregado com sucesso!');
});


// =============================================
// FIM DO ARQUIVO
// =============================================