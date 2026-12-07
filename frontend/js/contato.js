const form = document.getElementById('form-contato');
const confirmacao = document.getElementById('confirmacao');

form.addEventListener('submit', (evento) => {
  evento.preventDefault();

  const nome = document.getElementById('nome');
  const email = document.getElementById('email');
  const mensagem = document.getElementById('mensagem');
  const nota = document.querySelector('input[name="avaliacao"]:checked');

  if (!nome.value.trim()) {
    alert('Informe o seu nome.');
    return;
  }

  if (!email.value.trim() || !email.checkValidity()) {
    alert('Informe um e-mail válido.');
    return;
  }

  if (!nota) {
    alert('Escolha uma nota de 1 a 5.');
    return;
  }

  if (!mensagem.value.trim()) {
    alert('Escreva a sua dúvida ou sugestão.');
    return;
  }

  const dados = Object.fromEntries(new FormData(form));
  console.log(dados); // depois, é aqui que enviamos a mensagem

  form.hidden = true;
  confirmacao.hidden = false;
});