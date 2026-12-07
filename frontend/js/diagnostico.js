// ===== Elementos da página =====
const secao = document.getElementById('diagnostico');
const etapaModelo = document.getElementById('etapa-modelo');
const etapaAno = document.getElementById('etapa-ano');
const etapaProblemas = document.getElementById('etapa-problemas');
const resultado = document.getElementById('resultado');
const modelo = document.getElementById('modelo');
const ano = document.getElementById('ano');
const btnIniciar = document.getElementById('btn-iniciar');

// ===== Mostra só uma etapa por vez =====
function mostrarEtapa(etapa) {
  [etapaModelo, etapaAno, etapaProblemas, resultado].forEach(e => e.hidden = true);
  etapa.hidden = false;
}

// ===== Limpa os campos e volta para a etapa 1 =====
function reiniciar() {
  modelo.value = '';
  ano.value = '';

  const marcado = document.querySelector('input[name="problema"]:checked');
  if (marcado) marcado.checked = false;

  mostrarEtapa(etapaModelo);
}

// ===== Botão "Iniciar diagnóstico" =====
btnIniciar.addEventListener('click', () => {
  reiniciar();
  btnIniciar.hidden = true;   // some durante o diagnóstico
  secao.hidden = false;
  secao.scrollIntoView({ behavior: 'smooth' });
});

// ===== Veículo -> Ano =====
document.getElementById('btn-proximo').addEventListener('click', () => {
  if (!modelo.value.trim()) {
    alert('Informe o modelo e a motorização do veículo.');
    return;
  }
  mostrarEtapa(etapaAno);
});

// ===== Ano -> Veículo =====
document.getElementById('btn-voltar-ano').addEventListener('click', () => {
  mostrarEtapa(etapaModelo);
});

// ===== Ano -> Problemas =====
document.getElementById('btn-proximo-ano').addEventListener('click', () => {
  const valor = ano.value.trim();
  const anoMaximo = new Date().getFullYear() + 1;

  if (!/^\d{4}$/.test(valor) || Number(valor) < 1950 || Number(valor) > anoMaximo) {
    alert(`Informe um ano válido, com 4 dígitos (entre 1950 e ${anoMaximo}).`);
    return;
  }
  mostrarEtapa(etapaProblemas);
});

// ===== Problemas -> Ano =====
document.getElementById('btn-voltar').addEventListener('click', () => {
  mostrarEtapa(etapaAno);
});

// ===== Envio do diagnóstico =====
document.getElementById('btn-diagnosticar').addEventListener('click', () => {
  const escolhido = document.querySelector('input[name="problema"]:checked');

  if (!escolhido) {
    alert('Selecione um problema.');
    return;
  }

  const dados = {
    carro: modelo.value.trim(),
    ano: Number(ano.value.trim()),
    problema: escolhido.value
  };
  console.log(dados); // depois, é aqui que enviamos ao Python

  mostrarEtapa(resultado);
  document.getElementById('resultado-texto').textContent =
    'Em breve: o resultado do diagnóstico aparece aqui.';
});

// ===== Botão "Novo diagnóstico": volta para a tela inicial =====
document.getElementById('btn-novo').addEventListener('click', () => {
  reiniciar();
  secao.hidden = true;        // esconde o diagnóstico
  btnIniciar.hidden = false;  // o botão de iniciar volta a aparecer
  window.scrollTo({ top: 0, behavior: 'smooth' });
});