# Detection Engineering Platform

## Uma janela de tempo pode esconder um alerta?

Uma equipe de detecção quer distinguir redução de ruído de perda de cobertura. O exemplo conta eventos por usuário e aplicação e compara a decisão com rótulos fictícios.

### Como executar

1. Use **Code → Download ZIP** no GitHub e extraia a pasta. Também é possível clonar o repositório.
2. Abra o terminal na pasta que contém `run.py`. Confira a versão com `python --version`. Use Python 3.11 ou superior. Se necessário, substitua `python` por `py -3` no Windows ou `python3` no Linux e no macOS.
3. Execute os comandos abaixo em ordem. A demonstração principal usa só a biblioteca padrão e dados fictícios.

```sh
python run.py --check
python retest.py
python -m unittest discover -v
```

A primeira verificação deve exibir `Verified`. O reteste imprime a comparação e cria [o relatório local](#como-ler-o-resultado). A suíte termina com `OK`. Encontrar uma decisão de bloqueio no exemplo é compatível com um teste bem-sucedido.

### Como ler o resultado

Abra `local/retest/index.html` no navegador. Compare a tabela inicial e a lista de mudanças. Nos cartões abaixo, filtre por decisão e abra os detalhes para ver evidência, responsável e ação. O arquivo `local/retest/comparison.json` permite conferir os dados usados no relatório.

Com limiar 5, a janela fixa detecta 2 dos 3 casos positivos. A móvel identifica os 3, sem alertas falsos nos 3 negativos. Um grupo de seis eventos cruza o minuto 15. Essa pequena amostra serve para testar a lógica.

| Resultado | Como interpretar |
|---|---|
| HOLD | Interromper ou escalar a decisão indicada. |
| REVIEW | Pedir evidência ou uma avaliação humana. |
| CLEAR | O item atendeu ao critério específico na simulação. |
| Missing on retest | O item anterior sumiu. Conferir escopo e coleta antes de concluir. |
| Details changed | A classificação permaneceu igual, mas algum detalhe mudou. |

### Como testar outra hipótese

Compare a [entrada inicial](examples/input.json) e o [reteste](examples/retest.json). Depois dos comandos acima, faça uma cópia do segundo arquivo.

```sh
python -c "from shutil import copyfile; copyfile('examples/retest.json', 'local/variante.json')"
```

Mude `window` para `fixed`. Mantenha os seis casos. O caso `boundary` deve voltar à lista de omissões e a cobertura no limiar 5 deve cair para 66,7%.

```sh
python retest.py --before examples/retest.json --after local/variante.json --out local/variante
```

Confira `local/variante/index.html`. Para voltar à demonstração, rode `python retest.py`. Use uma pasta diferente a cada comparação que queira preservar. O comando de cópia substitui uma variante anterior de mesmo nome.

### Como usar a evidência

Antes de propor ajuste, o SOC deve repetir a comparação com outra população rotulada, medir volume de trabalho e revisar omissões. O [KQL](queries/signins.kql) usa janelas fixas. `python verify.py` verifica correspondência de arquivos sem executar consultas no Sentinel.

Registre a revisão do código, o escopo, os dois hashes de entrada, a decisão, a justificativa, o responsável e a data do próximo teste. O hash identifica os arquivos usados. A origem e a autorização precisam de confirmação separada.

### Diagnóstico rápido

- Se faltar um arquivo, confira a pasta atual e os caminhos passados na linha de comando.
- Se `--check` falhar, compare as entradas e o código com uma cópia limpa da mesma revisão antes de alterar qualquer referência.
- Se o comando retornar 2, confira a mensagem e a estrutura do JSON. Use UTF-8, chaves únicas e até 16 MiB por entrada. Desconsidere relatórios de uma execução anterior.
- Para estudar um cenário isolado, rode `python run.py` e abra `local/index.html`. A opção `--require-clear` devolve 1 quando pelo menos uma decisão exige análise ou bloqueio. Essa regra inclui todas as alternativas do exemplo.

Os arquivos gerados podem conter informações do cenário. Trabalhe com dados fictícios ou devidamente autorizados e minimizados. Mantenha entradas e saídas privadas fora do controle de versão.

## Como uma implantação legítima muda a fila de investigação

Rode `python behavior.py` e compare as linhas de volume, mediana e vizinhos em cada período. Na [fila diária](QUEUE.md), procure D19-U23. Mesmo com 16 falhas, o caso ficou fora das três vagas do modelo porque três usuários legítimos começaram a acessar mais aplicativos. Na fase anterior, o modelo e a mediana encontravam oito dos doze casos. Durante a implantação, cada um encontrou apenas um.

Com `python behavior.py --budget 6`, o modelo recupera só mais um caso nesse segundo período. São doze revisões adicionais. Quanto tempo sua equipe gastaria para recuperar esse caso? Compare o custo com manter a regra de contagem, que encontrou seis casos com três vagas diárias. Os dados são simulados. Não use a classificação para bloquear contas.

Use `python behavior.py --audit` para consultar os dias de referência e `python -m unittest test_behavior -v` para conferir o gráfico, o isolamento temporal e a independência da fila em relação aos rótulos. [Método e limitações](BEHAVIOR.md).
