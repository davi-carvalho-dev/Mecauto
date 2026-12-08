% 1. BASE DE CONHECIMENTO
% Possiveis defeitos
:- dynamic sintoma/1.

defeito(bateria_descarregada).
defeito(motor_arranque).
defeito(bomba_combustivel).
defeito(velas_ou_bobina).
defeito(alternador).
defeito(arrefecimento).
defeito(oleo_baixo).
defeito(pastilhas_freio).
defeito(pneu_murcho).
defeito(filtro_ar_sujo).

% 2. REGRAS DE DIAGNOSTICO
% Sintomas informados pelo usuario

% Bateria descarregada
diagnostico(bateria_descarregada) :-
    sintoma(painel_fraco),
    sintoma(arranque_nao_gira).

% Motor de arranque com defeito
diagnostico(motor_arranque) :-
    sintoma(painel_normal),
    sintoma(arranque_nao_gira).

% Falha na bomba de combustivel
diagnostico(bomba_combustivel) :-
    sintoma(arranque_gira),
    sintoma(motor_nao_pega),
    sintoma(sem_combustivel_no_motor).

% Falha nas velas ou bobina
diagnostico(velas_ou_bobina) :-
    sintoma(arranque_gira),
    sintoma(motor_engasga),
    sintoma(cheiro_combustivel).

% Falha no alternador
diagnostico(alternador) :-
        sintoma(bateria_descarrega_frequentemente),
        sintoma(painel_normal).

% Sistema de arrefecimento
diagnostico(arrefecimento) :-
    sintoma(temperatura_alta),
    sintoma(luz_temperatura_acesa).

% Nivel de oleo
diagnostico(oleo_baixo) :-
    sintoma(luz_oleo_acesa),
    sintoma(nivel_oleo_baixo).

% Pastilhas de freio
diagnostico(pastilhas_freio) :-
    sintoma(barulho_ao_frear),
    sintoma(ruido_metalico).

% Pneu murcho
diagnostico(pneu_murcho) :-
    sintoma(pneu_visivelmente_murcho),
    sintoma(perda_pressao_pneu).

% Filtro de ar
diagnostico(filtro_ar_sujo) :-
    sintoma(perda_potencia),
    sintoma(aumento_consumo).

% 3. DESCRICAO DOS DIAGNOSTICOS

descricao(bateria_descarregada,
    'Possivel bateria descarregada ou com baixa carga.').

descricao(motor_arranque,
    'Possivel defeito no motor de arranque, impedindo o funcionamento correto do sistema de partida.').

descricao(bomba_combustivel,
    'Possivel falha na bomba de combustivel, prejudicando o envio de combustivel ao motor.').

descricao(velas_ou_bobina,
    'Possivel falha nas velas de ignicao ou na bobina, causando dificuldades na queima do combustivel.').

descricao(alternador,
    'Possivel falha no alternador ou no sistema de carregamento da bateria.').

descricao(arrefecimento,
    'Possivel problema no sistema de arrefecimento, causando aumento excessivo da temperatura do motor.').

descricao(oleo_baixo,
    'Possivel nivel insuficiente de oleo no motor, podendo comprometer a lubrificacao dos componentes.').

descricao(pastilhas_freio,
    'Possivel desgaste nas pastilhas de freio, prejudicando a eficiencia da frenagem.').

descricao(pneu_murcho,
    'Possivel perda de pressao em um dos pneus, comprometendo a estabilidade e a seguranca do veiculo.').

descricao(filtro_ar_sujo,
    'Possivel obstrucao ou sujeira no filtro de ar, prejudicando a entrada de ar no motor.').

% 4. POSSIVEIS SOLUCOES

solucao(bateria_descarregada,
    'Verificar a tensao da bateria, os terminais e realizar um teste de carga. Se necessario, recarregar ou substituir a bateria.').

solucao(motor_arranque,
    'Verificar o motor de arranque, o rele, os fusiveis e as conexoes eletricas.').

solucao(bomba_combustivel,
    'Verificar a alimentacao eletrica da bomba, o fusivel e a pressao do combustivel. Substituir a bomba se confirmada a falha.').

solucao(velas_ou_bobina,
    'Inspecionar as velas de ignicao, os cabos e a bobina. Substituir os componentes defeituosos.').

solucao(alternador,
    'Verificar a tensao de carregamento, a correia e as conexoes. Reparar ou substituir o alternador se necessario.').

solucao(arrefecimento,
    'Verificar o nivel do liquido de arrefecimento, possiveis vazamentos, a ventoinha e a valvula termostatica.').

solucao(oleo_baixo,
    'Verificar o nivel do oleo e completar com o lubrificante especificado. Investigar vazamentos. Se a luz de pressao permanecer acesa, desligar o motor.').

solucao(pastilhas_freio,
    'Inspecionar as pastilhas e os discos de freio. Substituir os componentes desgastados.').

solucao(pneu_murcho,
    'Verificar a pressao, procurar furos ou vazamentos e realizar o reparo ou a substituicao do pneu.').

solucao(filtro_ar_sujo,
    'Inspecionar o filtro de ar e realizar a limpeza ou substituicao conforme a recomendacao do fabricante.').

% 5. CONSULTA PRINCIPAL

resultado(Defeito, Descricao, Solucao) :-
    (   diagnostico(Defeito),
        descricao(Defeito, Descricao),
        solucao(Defeito, Solucao)
    ->  true
    ;   Defeito = nao_identificado,
        Descricao = 'Nao foi possivel identificar o defeito.',
        Solucao = 'Nao existe uma descricao ou solucao disponivel.'
    ).

% 6. CONSULTA PARA CASOS SEM DIAGNOSTICO
    
resultado_sem_diagnostico :-
    \+ diagnostico(_).


% 7. ADICIONAR E REMOVER SINTOMAS

adicionar_sintoma(Sintoma) :-
    assertz(sintoma(Sintoma)).

remover_sintoma(Sintoma) :-
    retractall(sintoma(Sintoma)).

% 7. LIMPAR SINTOMAS

limpar_sintomas :-
    retractall(sintoma(_)).


% 8. INTERFACE PARA A API (FastAPI)
% O Python chama: swipl -q -g main_api -t halt diagnostico.pl
% e envia os sintomas pela entrada padrao, um por linha.
% Cada requisicao abre um processo swipl proprio, entao o estado dinamico
% sintoma/1 nunca e compartilhado entre usuarios diferentes.

% Todos os defeitos que casam com os sintomas. Se nenhum casar, devolve
% o caso "nao_identificado" (definido em resultado/3).
todos_resultados(Lista) :-
    findall(r(D, Desc, Sol),
            (   diagnostico(D),
                descricao(D, Desc),
                solucao(D, Sol)
            ),
            Encontrados),
    (   Encontrados == []
    ->  resultado(D, Desc, Sol),
        Lista = [r(D, Desc, Sol)]
    ;   Lista = Encontrados
    ).

% Le os sintomas da entrada padrao (um por linha) e imprime um defeito
% por linha:  defeito <TAB> descricao <TAB> solucao
main_api :-
    read_string(user_input, _, Texto),
    split_string(Texto, "\n", " \t\r", Partes),
    exclude(==(""), Partes, Linhas),
    maplist(atom_string, Sintomas, Linhas),
    limpar_sintomas,
    forall(member(S, Sintomas), adicionar_sintoma(S)),
    todos_resultados(Lista),
    forall(member(r(D, Desc, Sol), Lista),
           format("~w\t~w\t~w~n", [D, Desc, Sol])).
