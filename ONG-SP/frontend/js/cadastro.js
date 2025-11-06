// =============================================
// ARQUIVO: cadastro.js
// Descrição: JavaScript para a página de cadastro de usuários
// Autor: Desenvolvedor Web - São Paulo, SP
// Data: 2025-11-06
// =============================================

/**
 * Executa quando o DOM estiver completamente carregado
 */
document.addEventListener('DOMContentLoaded', async () => {
    // Verificar se o usuário já está logado
    // Se estiver, redireciona para a página inicial
    const sessao = await verificarSessao();
    if (sessao.logado) {
        window.location.href = 'index.html';
        return;
    }
    
    // Obter elementos do formulário
    const formCadastro = document.getElementById('formCadastro');
    const btnCadastrar = document.getElementById('btnCadastrar');
    
    /**
     * Event listener para o submit do formulário de cadastro
     * Valida os dados e envia para a API
     */
    formCadastro.addEventListener('submit', async (e) => {
        // Prevenir o comportamento padrão do formulário (recarregar a página)
        e.preventDefault();
        
        // Coletar todos os dados dos campos do formulário
        const dados = {
            nome_completo: document.getElementById('nomeCompleto').value.trim(),
            email: document.getElementById('email').value.trim(),
            senha: document.getElementById('senha').value,
            celular: document.getElementById('celular').value.trim(),
            cidade: document.getElementById('cidade').value.trim(),
            endereco: document.getElementById('endereco').value.trim(),
            bairro: document.getElementById('bairro').value.trim()
        };
        
        // ===== VALIDAÇÕES NO FRONTEND =====
        
        // Validar nome completo (mínimo 3 caracteres)
        if (!dados.nome_completo || dados.nome_completo.length < 3) {
            exibirAlerta('Nome completo deve ter no mínimo 3 caracteres.', 'error');
            return;
        }
        
        // Validar formato do e-mail usando função do main.js
        if (!validarEmail(dados.email)) {
            exibirAlerta('Por favor, insira um e-mail válido.', 'error');
            return;
        }
        
        // Validar senha usando função do main.js
        const validacaoSenha = validarSenha(dados.senha);
        if (!validacaoSenha.valida) {
            exibirAlerta(validacaoSenha.mensagem, 'error');
            return;
        }
        
        // Validar formato do celular usando função do main.js
        if (!validarCelular(dados.celular)) {
            exibirAlerta('Por favor, insira um celular válido com DDD (ex: 11987654321).', 'error');
            return;
        }
        
        // Validar se todos os campos de endereço foram preenchidos
        if (!dados.cidade || !dados.endereco || !dados.bairro) {
            exibirAlerta('Todos os campos são obrigatórios. Preencha cidade, endereço e bairro.', 'error');
            return;
        }
        
        // ===== ENVIAR DADOS PARA A API =====
        
        // Ativar loading no botão (desabilita e mostra "Carregando...")
        toggleLoadingButton(btnCadastrar, true);
        
        // Chamar função da API para cadastrar usuário (definida em main.js)
        const resultado = await cadastrarUsuario(dados);
        
        // Desativar loading no botão
        toggleLoadingButton(btnCadastrar, false);
        
        // Verificar resultado do cadastro
        if (resultado.sucesso) {
            // Cadastro realizado com sucesso
            exibirAlerta(resultado.mensagem + ' Redirecionando...', 'success');
            
            // Redirecionar para a página inicial após 1.5 segundos
            // O login é feito automaticamente pela API após o cadastro
            setTimeout(() => {
                window.location.href = 'index.html';
            }, 1500);
        } else {
            // Erro no cadastro (e-mail já existe, campos inválidos, etc.)
            exibirAlerta(resultado.mensagem, 'error');
        }
    });
});

// =============================================
// FIM DO ARQUIVO
// =============================================