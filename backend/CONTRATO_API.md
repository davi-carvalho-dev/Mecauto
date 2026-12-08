# Contrato da API MECAUTO (para o front)

Base: `http://127.0.0.1:8000` (rodando `uvicorn main:app --reload` dentro de `backend/`).
Documentação interativa e testes manuais: `http://127.0.0.1:8000/docs`.

## POST /diagnostico

**Envio (JSON)**

```json
{ "carro": "Gol 1.0", "ano": 2015, "sintomas": ["painel_fraco", "arranque_nao_gira"] }
```

- `carro`: texto (2 a 60 caracteres).
- `ano`: número (aceita "2015" como texto também). Entre 1950 e o próximo ano.
- `sintomas`: lista com pelo menos 1 item, usando **exatamente** os nomes da tabela abaixo.
- Não enviar a categoria: ela serve só para navegar no front.

**200 OK**

```json
{
  "id": "6571f0c2...",
  "carro": "Gol 1.0",
  "ano": 2015,
  "diagnosticos": [
    { "defeito": "bateria_descarregada", "descricao": "Possivel bateria ...", "solucao": "Verificar a tensao ..." }
  ]
}
```

- Pode vir mais de um diagnóstico (mostrar todos).
- Se nada casar, vem um item com `"defeito": "nao_identificado"`.
- `id` é `null` quando o MongoDB está fora do ar (o diagnóstico vem mesmo assim; pode ignorar o id).

**422 (dados inválidos)** — mostrar `mensagem` ao usuário (já em português):

```json
{ "mensagem": "Painel fraco e painel normal não podem ser informados juntos.", "mensagens": ["..."], "detail": [] }
```

**500 (falha interna)** — `{ "detail": "Não foi possível consultar a base de conhecimento. Tente novamente." }`

## Sintomas por categoria

| Categoria | Sintomas |
|---|---|
| Partida, ignição e elétrica | `painel_fraco`, `painel_normal`, `arranque_gira`, `arranque_nao_gira`, `motor_nao_pega`, `sem_combustivel_no_motor`, `motor_engasga`, `cheiro_combustivel`, `bateria_descarrega_frequentemente` |
| Arrefecimento e óleo | `temperatura_alta`, `luz_temperatura_acesa`, `luz_oleo_acesa`, `nivel_oleo_baixo` |
| Freios | `barulho_ao_frear`, `ruido_metalico` |
| Pneus e desempenho | `pneu_visivelmente_murcho`, `perda_pressao_pneu`, `perda_potencia`, `aumento_consumo` |

Conflitos (o back rejeita com 422): `painel_fraco` + `painel_normal`, e `arranque_gira` + `arranque_nao_gira`.
Use **radio** para essas duas duplas e checkbox para o resto.

## Exemplo de chamada no JS

```js
const API_URL = 'http://127.0.0.1:8000';

async function diagnosticar(carro, ano, sintomas) {
  const resp = await fetch(`${API_URL}/diagnostico`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ carro, ano, sintomas }),
  });
  const dados = await resp.json();
  if (!resp.ok) throw new Error(dados.mensagem || dados.detail || 'Erro ao diagnosticar.');
  return dados.diagnosticos;
}
```
