// =============================================
// ARQUIVO: login.js
// Descrição: JavaScript para a página de login
// Autor: Desenvolvedor Web - São Paulo, SP
// Data: 2025-11-05
// =============================================

document.addEventListener('DOMContentLoaded', async () => {
    // Verificar se já está logado
    const sessao = await verificarSessao();
    if (sessao.logado) {
        // Se já está logado, redireciona para a página inicial
        window.location.href = 'index.html';
        return;
    }
    
    // Obter elementos do formulário
    const formLogin = document.getElementById('formLogin');
    const btnLogin = document.getElementById('btnLogin');
    
    // Event listener do formulário de login
    formLogin.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Obter valores dos campos
        const email = document.getElementById('email').value.trim();
        const senha = document.getElementById('senha').value;
        
        // Validações básicas no frontend
        if (!validarEmail(email)) {
            exibirAlerta('Por favor, insira um e-mail válido.', 'error');
            return;
        }
        
        if (!senha) {
            exibirAlerta('Por favor, insira sua senha.', 'error');
            return;
        }
        
        // Ativar loading no botão
        toggleLoadingButton(btnLogin, true);
        
        // Realizar login chamando a API
        const resultado = await realizarLogin(email, senha);
        
        // Desativar loading
        toggleLoadingButton(btnLogin, false);
        
        if (resultado.sucesso) {
            // Login bem-sucedido
            exibirAlerta(resultado.mensagem, 'success');
            
            // Redirecionar para a página inicial após 1 segundo
            setTimeout(() => {
                window.location.href = 'index.html';
            }, 1000);
        } else {
            // Erro no login
            exibirAlerta(resultado.mensagem, 'error');
        }
    });
});

// =============================================
// FIM DO ARQUIVO
// =============================================