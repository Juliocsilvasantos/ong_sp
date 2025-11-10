// dados_pessoais.js
let modoEdicao = false;

document.addEventListener('DOMContentLoaded', async () => {
    await protegerPagina();
    await carregarDadosUsuario();
    
    document.getElementById('btnEditar').addEventListener('click', toggleModoEdicao);
    document.getElementById('formDados').addEventListener('submit', salvarAlteracoes);
});

async function carregarDadosUsuario() {
    const resultado = await obterDadosUsuario();
    
    if (resultado.sucesso) {
        const usuario = resultado.usuario;
        document.getElementById('nomeCompleto').value = usuario.nome_completo || '';
        document.getElementById('email').value = usuario.email || '';
        document.getElementById('celular').value = usuario.celular || '';
        document.getElementById('cidade').value = usuario.cidade || '';
        document.getElementById('endereco').value = usuario.endereco || '';
        document.getElementById('bairro').value = usuario.bairro || '';
        document.getElementById('ong').value = usuario.ong || '';
    } else {
        exibirAlerta('Erro ao carregar dados do usuário.', 'error');
    }
}

function toggleModoEdicao() {
    modoEdicao = !modoEdicao;
    const campos = ['nomeCompleto', 'email', 'celular', 'cidade', 'endereco', 'bairro', 'ong'];
    
    campos.forEach(campoId => {
        const campo = document.getElementById(campoId);
        campo.disabled = !modoEdicao;
    });
    
    const icones = document.querySelectorAll('.field-icon');
    icones.forEach(icone => {
        icone.textContent = modoEdicao ? '🔓' : '🔒';
    });
    
    const btnEditar = document.getElementById('btnEditar');
    const btnSalvar = document.getElementById('btnSalvar');
    
    if (modoEdicao) {
        btnEditar.style.display = 'none';
        btnSalvar.style.display = 'block';
    } else {
        btnEditar.style.display = 'block';
        btnSalvar.style.display = 'none';
    }
}

async function salvarAlteracoes(e) {
    e.preventDefault();
    
    const dados = {
        nome_completo: document.getElementById('nomeCompleto').value.trim(),
        email: document.getElementById('email').value.trim(),
        celular: document.getElementById('celular').value.trim(),
        cidade: document.getElementById('cidade').value.trim(),
        endereco: document.getElementById('endereco').value.trim(),
        bairro: document.getElementById('bairro').value.trim(),
        ong: document.getElementById('ong').value
    };
    
    if (!validarEmail(dados.email)) {
        exibirAlerta('Por favor, insira um e-mail válido.', 'error');
        return;
    }
    
    if (!validarCelular(dados.celular)) {
        exibirAlerta('Por favor, insira um celular válido.', 'error');
        return;
    }
    
    if (!dados.nome_completo || !dados.cidade || !dados.endereco || !dados.bairro) {
        exibirAlerta('Todos os campos são obrigatórios.', 'error');
        return;
    }
    
    const btnSalvar = document.getElementById('btnSalvar');
    toggleLoadingButton(btnSalvar, true);
    
    const resultado = await atualizarDadosUsuario(dados);
    
    toggleLoadingButton(btnSalvar, false);
    
    if (resultado.sucesso) {
        exibirAlerta(resultado.mensagem, 'success');
        toggleModoEdicao();
        await carregarDadosUsuario();
    } else {
        exibirAlerta(resultado.mensagem, 'error');
    }
}