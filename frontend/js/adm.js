// adm.js
document.addEventListener('DOMContentLoaded', async () => {
    await protegerPaginaAdmin();
    await carregarUsuarios();
    
    document.getElementById('btnFiltrar').addEventListener('click', aplicarFiltros);
    
    document.getElementById('filtroNome').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') aplicarFiltros();
    });
    
    document.getElementById('filtroCidade').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') aplicarFiltros();
    });
});

async function carregarUsuarios(filtros = {}) {
    const corpoTabela = document.getElementById('corpoTabela');
    const btnFiltrar = document.getElementById('btnFiltrar');
    
    toggleLoadingButton(btnFiltrar, true);
    corpoTabela.innerHTML = '<tr><td colspan="7" style="text-align: center; padding: 2rem;">Carregando dados...</td></tr>';
    
    const resultado = await listarUsuarios(filtros);
    
    toggleLoadingButton(btnFiltrar, false);
    
    if (resultado.sucesso) {
        const usuarios = resultado.usuarios;
        
        atualizarEstatisticas(usuarios);
        
        if (usuarios.length === 0) {
            corpoTabela.innerHTML = `
                <tr>
                    <td colspan="7" style="text-align: center; padding: 2rem;">
                        Nenhum usuário encontrado com os filtros aplicados.
                    </td>
                </tr>
            `;
        } else {
            corpoTabela.innerHTML = '';
            
            usuarios.forEach(usuario => {
                const linha = document.createElement('tr');
                linha.innerHTML = `
                    <td>${usuario.nome_completo}</td>
                    <td>${usuario.email}</td>
                    <td>${usuario.celular}</td>
                    <td>${usuario.cidade}</td>
                    <td>${usuario.endereco}</td>
                    <td>${usuario.bairro}</td>
                    <td>
                        ${usuario.ong ? 
                            `<span style="padding: 0.25rem 0.5rem; border-radius: 0.25rem; background-color: ${obterCorOng(usuario.ong)}; color: white; font-size: 0.85rem; font-weight: 500; white-space: nowrap;">
                                ${usuario.ong}
                            </span>` 
                            : '<em style="color: #9ca3af;">Não inscrito</em>'
                        }
                    </td>
                `;
                corpoTabela.appendChild(linha);
            });
        }
    } else {
        corpoTabela.innerHTML = `
            <tr>
                <td colspan="7" style="text-align: center; padding: 2rem; color: var(--cor-erro);">
                    Erro ao carregar usuários. Tente novamente.
                </td>
            </tr>
        `;
        exibirAlerta(resultado.mensagem, 'error');
    }
}

function atualizarEstatisticas(usuarios) {
    const totalUsuarios = usuarios.length;
    const totalAmbiental = usuarios.filter(u => u.ong === 'Ong Ambiental').length;
    const totalEducacional = usuarios.filter(u => u.ong === 'Ong Educacional').length;
    const totalSaude = usuarios.filter(u => u.ong === 'Ong Saúde').length;
    
    document.getElementById('totalUsuarios').textContent = totalUsuarios;
    document.getElementById('totalAmbiental').textContent = totalAmbiental;
    document.getElementById('totalEducacional').textContent = totalEducacional;
    document.getElementById('totalSaude').textContent = totalSaude;
}

function aplicarFiltros() {
    const filtros = {};
    
    const nome = document.getElementById('filtroNome').value.trim();
    const cidade = document.getElementById('filtroCidade').value.trim();
    const ong = document.getElementById('filtroOng').value;
    
    if (nome) filtros.nome = nome;
    if (cidade) filtros.cidade = cidade;
    if (ong) filtros.ong = ong;
    
    carregarUsuarios(filtros);
}

function obterCorOng(tipoOng) {
    switch(tipoOng) {
        case 'Ong Ambiental':
            return '#10b981';
        case 'Ong Educacional':
            return '#f59e0b';
        case 'Ong Saúde':
            return '#ef4444';
        default:
            return '#6b7280';
    }
}