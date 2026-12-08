// ===== Configuração central da API =====
// FastAPI (mesma origem): deixe vazio. Live Server: usa 127.0.0.1:8000.
// Para personalizar, defina window.MECAUTO_API_URL antes deste arquivo.
const API_BASE_URL = (() => {
  if (typeof window.MECAUTO_API_URL === 'string') {
    return window.MECAUTO_API_URL.replace(/\/+$/, '');
  }
  return window.location.port === '8000' ? '' : 'http://127.0.0.1:8000';
})();

// Identificadores abaixo devem permanecer idênticos ao Enum SintomasProlog.
const sintomasPorCategoria = {
  ignicao: {
    titulo: 'Partida, ignição e elétrica',
    grupos: [
      { titulo: 'Painel', sintomas: [
        { valor: 'painel_fraco', texto: 'Painel fraco ou com luzes fracas', grupo: 'painel' },
        { valor: 'painel_normal', texto: 'Painel acende normalmente', grupo: 'painel' },
      ]},
      { titulo: 'Motor de arranque', sintomas: [
        { valor: 'arranque_gira', texto: 'Motor de arranque gira', grupo: 'arranque' },
        { valor: 'arranque_nao_gira', texto: 'Motor de arranque não gira', grupo: 'arranque' },
      ]},
      { titulo: 'Motor e alimentação', sintomas: [
        { valor: 'motor_nao_pega', texto: 'Motor não pega' },
        { valor: 'sem_combustivel_no_motor', texto: 'Não chega combustível ao motor' },
        { valor: 'motor_engasga', texto: 'Motor engasga ou falha' },
        { valor: 'cheiro_combustivel', texto: 'Sinto cheiro de combustível' },
        { valor: 'bateria_descarrega_frequentemente', texto: 'A bateria descarrega frequentemente' },
      ]},
    ],
  },
  arrefecimento: {
    titulo: 'Arrefecimento e óleo',
    grupos: [{ titulo: 'Temperatura e lubrificação', sintomas: [
      { valor: 'temperatura_alta', texto: 'Temperatura do motor elevada' },
      { valor: 'luz_temperatura_acesa', texto: 'Luz de temperatura acesa' },
      { valor: 'luz_oleo_acesa', texto: 'Luz do óleo acesa' },
      { valor: 'nivel_oleo_baixo', texto: 'Nível de óleo baixo' },
    ]}],
  },
  freios: {
    titulo: 'Freios',
    grupos: [{ titulo: 'Ruídos e frenagem', sintomas: [
      { valor: 'barulho_ao_frear', texto: 'Barulho ao frear' },
      { valor: 'ruido_metalico', texto: 'Ruído metálico nas rodas' },
    ]}],
  },
  pneus: {
    titulo: 'Pneus e desempenho',
    grupos: [{ titulo: 'Pneus e comportamento do veículo', sintomas: [
      { valor: 'pneu_visivelmente_murcho', texto: 'Pneu visivelmente murcho' },
      { valor: 'perda_pressao_pneu', texto: 'Pneu perde pressão frequentemente' },
      { valor: 'perda_potencia', texto: 'Veículo apresenta perda de potência' },
      { valor: 'aumento_consumo', texto: 'Aumento do consumo de combustível' },
    ]}],
  },
};

const $ = (id) => document.getElementById(id);
const secao = $('diagnostico');
const boasVindas = $('boas-vindas');
const etapaModelo = $('etapa-modelo');
const etapaAno = $('etapa-ano');
const etapaProblemas = $('etapa-problemas');
const etapaSintomas = $('etapa-sintomas');
const resultado = $('resultado');
const modelo = $('modelo');
const ano = $('ano');
const btnDiagnosticar = $('btn-diagnosticar');
const mensagemErro = $('mensagem-erro');
$('ano').max = String(new Date().getFullYear() + 1);
const etapas = [etapaModelo, etapaAno, etapaProblemas, etapaSintomas, resultado];
let categoriaAtual = null;

function mostrarEtapa(etapa) {
  etapas.forEach((item) => { item.hidden = item !== etapa; });
  const indice = etapas.indexOf(etapa);
  $('contador-etapa').textContent = indice === 4 ? 'CONCLUÍDO' : `ETAPA ${indice + 1} DE 4`;
  $('progresso').style.width = `${indice === 4 ? 100 : (indice + 1) * 25}%`;
  limparErro();
}

function mostrarErro(mensagem) {
  mensagemErro.textContent = mensagem;
  mensagemErro.hidden = false;
  mensagemErro.scrollIntoView({ behavior: 'smooth', block: 'center' });
}
function limparErro() {
  mensagemErro.textContent = '';
  mensagemErro.hidden = true;
}
function limparSintomas() {
  $('lista-sintomas').replaceChildren();
}
function reiniciar() {
  modelo.value = '';
  ano.value = '';
  categoriaAtual = null;
  document.querySelectorAll('input[name="categoria"]').forEach((input) => { input.checked = false; });
  limparSintomas();
  $('resultado-texto').replaceChildren();
  mostrarEtapa(etapaModelo);
}

$('btn-iniciar').addEventListener('click', () => {
  reiniciar();
  boasVindas.hidden = true;
  secao.hidden = false;
  secao.scrollIntoView({ behavior: 'smooth', block: 'start' });
});

$('btn-proximo').addEventListener('click', () => {
  if (modelo.value.trim().length < 2 || modelo.value.trim().length > 60) {
    mostrarErro('Informe o modelo do veículo com pelo menos 2 e no máximo 60 caracteres.');
    modelo.focus();
    return;
  }
  mostrarEtapa(etapaAno);
  ano.focus();
});

$('btn-voltar-ano').addEventListener('click', () => mostrarEtapa(etapaModelo));

$('btn-proximo-ano').addEventListener('click', () => {
  const valor = ano.value.trim();
  const anoMaximo = new Date().getFullYear() + 1;
  if (!/^\d{4}$/.test(valor) || Number(valor) < 1950 || Number(valor) > anoMaximo) {
    mostrarErro(`Informe um ano válido, entre 1950 e ${anoMaximo}.`);
    ano.focus();
    return;
  }
  mostrarEtapa(etapaProblemas);
});

$('btn-voltar').addEventListener('click', () => mostrarEtapa(etapaAno));

$('btn-escolher-sintomas').addEventListener('click', () => {
  const selecionada = document.querySelector('input[name="categoria"]:checked');
  if (!selecionada) {
    mostrarErro('Selecione uma categoria para continuar.');
    return;
  }
  categoriaAtual = selecionada.value;
  renderizarSintomas(categoriaAtual);
  mostrarEtapa(etapaSintomas);
});

function renderizarSintomas(categoria) {
  const dados = sintomasPorCategoria[categoria];
  const lista = $('lista-sintomas');
  lista.replaceChildren();
  $('titulo-sintomas').textContent = dados.titulo;

  dados.grupos.forEach((grupo, indiceGrupo) => {
    const bloco = document.createElement('section');
    bloco.className = 'symptom-group';
    const titulo = document.createElement('h4');
    titulo.textContent = grupo.titulo;
    bloco.append(titulo);

    grupo.sintomas.forEach((sintoma) => {
      const label = document.createElement('label');
      label.className = 'symptom-option';
      const input = document.createElement('input');
      input.type = sintoma.grupo ? 'radio' : 'checkbox';
      input.name = sintoma.grupo ? `sintoma-${sintoma.grupo}` : `sintoma-${categoria}-${indiceGrupo}-${sintoma.valor}`;
      input.value = sintoma.valor;
      input.dataset.sintoma = 'true';
      label.append(input, document.createTextNode(sintoma.texto));
      bloco.append(label);
    });
    lista.append(bloco);
  });
}

$('btn-voltar-sintomas').addEventListener('click', () => mostrarEtapa(etapaProblemas));

btnDiagnosticar.addEventListener('click', async () => {
  const sintomas = [...$('lista-sintomas').querySelectorAll('input[data-sintoma]:checked')]
    .map((input) => input.value);

  if (sintomas.length === 0) {
    mostrarErro('Selecione pelo menos um sintoma para realizar o diagnóstico.');
    return;
  }

  // Validação preventiva no front; o Pydantic continua sendo a validação definitiva.
  const conflitos = [
    ['painel_fraco', 'painel_normal'],
    ['arranque_gira', 'arranque_nao_gira'],
  ];
  if (conflitos.some((par) => par.every((item) => sintomas.includes(item)))) {
    mostrarErro('As opções selecionadas apresentam informações conflitantes. Revise os sintomas.');
    return;
  }

  const payload = {
    carro: modelo.value.trim(),
    ano: Number(ano.value),
    sintomas,
  };

  btnDiagnosticar.disabled = true;
  btnDiagnosticar.textContent = 'Analisando…';
  limparErro();

  try {
    const resposta = await fetch(`${API_BASE_URL}/diagnostico`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify(payload),
    });

    let dados;
    try {
      dados = await resposta.json();
    } catch {
      throw new Error(`A API retornou uma resposta inválida (HTTP ${resposta.status}).`);
    }

    if (!resposta.ok) {
      if (resposta.status === 422) {
        throw new Error(dados.mensagem || dados.mensagens?.join(' ') || 'Confira os dados e os sintomas selecionados.');
      }
      if (resposta.status === 500) {
        throw new Error(typeof dados.detail === 'string'
          ? dados.detail
          : 'Ocorreu uma falha durante a análise. Tente novamente.');
      }
      throw new Error(dados.mensagem || dados.detail || `Não foi possível concluir o diagnóstico (HTTP ${resposta.status}).`);
    }

    renderizarResultado(dados);
    mostrarEtapa(resultado);
    resultado.scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (erro) {
    const mensagem = erro instanceof TypeError
      ? 'Não foi possível conectar à API. Confirme se o FastAPI está em execução e se a URL configurada está correta.'
      : erro.message;
    mostrarErro(mensagem);
  } finally {
    btnDiagnosticar.disabled = false;
    btnDiagnosticar.textContent = 'Analisar veículo →';
  }
});

function renderizarResultado(dados) {
  const container = $('resultado-texto');
  container.replaceChildren();

  const resumo = document.createElement('p');
  resumo.className = 'result-summary';
  resumo.textContent = `Veículo analisado: ${dados.carro} · ${dados.ano}`;
  container.append(resumo);

  const diagnosticos = Array.isArray(dados.diagnosticos) ? dados.diagnosticos : [];
  const semIdentificacao = diagnosticos.length === 0
    || diagnosticos.every((item) => item.defeito === 'nao_identificado');

  if (semIdentificacao) {
    const mensagem = document.createElement('p');
    mensagem.className = 'result-status';
    mensagem.textContent = 'Não foi possível identificar um defeito específico com os sintomas informados. Isso não significa necessariamente que o veículo esteja sem problemas. Tente uma nova análise com outros sintomas ou procure um profissional.';
    container.append(mensagem);
  } else {
    diagnosticos.forEach((item, indice) => {
      if (item.defeito === 'nao_identificado') return;
      const artigo = document.createElement('article');
      artigo.className = 'result-diagnostico';
      const titulo = document.createElement('h4');
      titulo.textContent = `Possibilidade ${indice + 1}: ${item.defeito.replaceAll('_', ' ')}`;
      const descricaoLabel = document.createElement('span');
      descricaoLabel.className = 'result-label';
      descricaoLabel.textContent = 'Descrição';
      const descricao = document.createElement('p');
      descricao.textContent = item.descricao;
      const solucaoLabel = document.createElement('span');
      solucaoLabel.className = 'result-label';
      solucaoLabel.textContent = 'O que verificar';
      solucaoLabel.style.display = 'block';
      solucaoLabel.style.marginTop = '15px';
      const solucao = document.createElement('p');
      solucao.textContent = item.solucao;
      artigo.append(titulo, descricaoLabel, descricao, solucaoLabel, solucao);
      container.append(artigo);
    });
  }

  const aviso = document.createElement('p');
  aviso.className = 'aviso-resultado';
  aviso.textContent = 'Este resultado apresenta possibilidades baseadas nos sintomas informados e não substitui a inspeção e avaliação de um profissional qualificado.';
  container.append(aviso);

  if (dados.id) console.info('Diagnóstico registrado no MongoDB:', dados.id);
  else console.info('Diagnóstico retornado sem ID de persistência (MongoDB indisponível ou não confirmado).');
}

$('btn-novo').addEventListener('click', () => {
  reiniciar();
  secao.hidden = false;
  boasVindas.hidden = true;
  modelo.focus();
  secao.scrollIntoView({ behavior: 'smooth', block: 'start' });
});
