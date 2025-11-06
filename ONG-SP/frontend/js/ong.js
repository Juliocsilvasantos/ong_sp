// ong.js
function configurarPaginaOng(tipoOng, nomeSimples) {
    const btnInscrever = document.getElementById('btnInscrever');
    
    if (btnInscrever) {
        btnInscrever.addEventListener('click', async () => {
            const sessao = await verificarSessao();
            
            if (!sessao.logado) {
                exibirAlerta('Você precisa estar logado para se inscrever. Redirecionando para login...', 'warning');
                setTimeout(() => {
                    window.location.href = 'login.html';
                }, 2000);
                return;
            }
            
            exibirModalConfirmacao(
                '🤔 Confirmar Inscrição',
                `Tem certeza que deseja se inscrever para ONGs de ${nomeSimples}?`,
                async () => {
                    toggleLoadingButton(btnInscrever, true);
                    
                    const resultado = await inscreverEmOng(tipoOng);
                    
                    toggleLoadingButton(btnInscrever, false);
                    
                    if (resultado.sucesso) {
                        exibirAlerta(
                            `✅ Inscrição realizada com sucesso! Você está inscrito na ${tipoOng}.`,
                            'success'
                        );
                        
                        btnInscrever.textContent = '✅ Você está inscrito';
                        btnInscrever.disabled = true;
                        btnInscrever.style.opacity = '0.6';
                        btnInscrever.style.cursor = 'not-allowed';
                    } else {
                        exibirAlerta(resultado.mensagem, 'error');
                    }
                }
            );
        });
    }
    
    verificarInscricao(tipoOng);
}

async function verificarInscricao(tipoOng) {
    const sessao = await verificarSessao();
    
    if (sessao.logado) {
        const resultado = await obterDadosUsuario();
        
        if (resultado.sucesso && resultado.usuario.ong === tipoOng) {
            const btnInscrever = document.getElementById('btnInscrever');
            if (btnInscrever) {
                btnInscrever.textContent = '✅ Você está inscrito';
                btnInscrever.disabled = true;
                btnInscrever.style.opacity = '0.6';
                btnInscrever.style.cursor = 'not-allowed';
            }
        }
    }
}