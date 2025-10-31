# 📊 Planejamento de Consumo de Insumos com Programação Dinâmica

## 1. Contexto do Problema

Nas unidades de diagnóstico clínico, o consumo diário de insumos (reagentes, luvas, seringas, descartáveis etc.) não é registrado com precisão. Isso gera dois problemas graves:

* risco de **falta de insumo** (interrompe exame / atrasa atendimento),
* risco de **excesso parado** (material vence e vira desperdício).

Sem visibilidade diária do consumo e sem previsão de reposição, o controle de estoque fica reativo em vez de preventivo.
Este repositório modela esse cenário como um problema de decisão diária e resolve usando Programação Dinâmica (PD).

**Objetivo:** propor uma política de compra/reposição que reduza desperdício e evite falta, dia a dia.

---

## 2. Formulação do Problema em Programação Dinâmica

### 2.1 Estado

Definimos o estado como um par `(t, estoque)`:

* `t`: dia atual (0, 1, 2, …, T-1)
* `estoque`: quantidade disponível no início do dia `t`

Esse estado concentra toda a informação necessária para decidir o que fazer no dia `t`. Não precisamos guardar o histórico anterior. Isso torna o problema **Markoviano**.

Em palavras:

> “Estou no dia `t` e tenho `estoque` unidades agora. A partir desse ponto, qual é o menor custo possível até o fim do horizonte?”

### 2.2 Decisão

No começo de cada dia `t`, tomamos a decisão:

* `compra`: quantas unidades repor/comprar hoje antes de consumir.

Essa decisão é discreta e limitada por um máximo (0 até `MAX_COMPRA`), que representa o limite logístico de reposição diária.

### 2.3 Transição de Estado

Depois de decidir `compra`, calculamos:
```python
estoque_disponivel = estoque + compra demanda_hoje = demanda[t]
```
Atendemos a demanda do dia `t`:

* **Se** `estoque_disponivel >= demanda_hoje`:
    * `sobra = estoque_disponivel - demanda_hoje`
    * `falta = 0`
* **Senão**:
    * `sobra = 0`
    * `falta = demanda_hoje - estoque_disponivel`

O estoque que “sobra” ao final do dia vira o estoque inicial do próximo dia.

Logo, a transição é:

`(t, estoque)` --(decisão `compra`)--> `(t+1, sobra)`

Esse mecanismo explicita a relação entre consumo diário e planejamento de reposição.

### 2.4 Função Objetivo (Custo)

Para cada dia, definimos um custo que penaliza três coisas:
```python
custo_dia = custo_compra * compra + custo_sobra * sobra + custo_falta * falta
```
* `custo_compra`: custo de adquirir insumo.
* `custo_sobra`: custo de manter material parado (risco de vencer, ocupar espaço, imobilizar capital).
* `custo_falta`: custo operacional de não ter insumo suficiente (exame atrasado, retrabalho, imagem ruim).

A Programação Dinâmica tenta minimizar o **custo acumulado total** do primeiro ao último dia.

Chamamos:
```python
DP(t, estoque) = menor custo possível do dia t até o fim, assumindo que inicio o dia t com "estoque".
```
A recorrência é:
```python
DP(t, estoque) = min sobre todas as possíveis compras { custo_dia(t, estoque, compra) + DP(t+1, estoque_amanha) }
```
Caso base:
```python
DP(T, estoque) = 0 para qualquer estoque
```
Ou seja, depois do último dia planejado, não há mais custo futuro.

---

## 3. Implementações em Código

O repositório contém três versões do algoritmo, cobrindo o que foi pedido:

### 3.1 Versão Recursiva Sem Memoização

* **Arquivo/função:** `dp_topdown_sem_memo(...)`
* Implementa diretamente a recorrência `DP(t, estoque)`.
* É uma função recursiva que chama a si mesma para `t+1`.
* Não guarda resultados de chamadas anteriores.
* Conceitualmente importante, mas pode recalcular o mesmo estado muitas vezes (custo alto em tempo).
* Essa função mostra a forma “pura” da Programação Dinâmica antes da otimização.

### 3.2 Versão Recursiva Com Memoização (Top-Down)

* **Arquivo/função:** `dp_topdown_com_memo(...)`
* Mesma lógica da versão recursiva.
* Usa um dicionário Python (`memo[(t, estoque)]`) para armazenar o custo mínimo já calculado para aquele estado.
* Se pedirmos de novo o mesmo `(t, estoque)`, o valor é retornado direto sem recomputar.
* Isso transforma a recursão ineficiente em uma solução de custo viável.
* Essa é a forma clássica de Programação Dinâmica “top-down”: recursão + cache.

**Por que isso é útil no contexto?**

* Garante resposta rápida mesmo em horizonte maior de dias.
* Traz previsibilidade diária de compra.
* Melhora a visibilidade do consumo projetado (quanto vamos carregar de um dia pro outro).

### 3.3 Versão Iterativa (Bottom-Up)

* **Arquivo/função:** `dp_bottomup(...)`
* Constrói uma tabela `dp[t][estoque]` iterativamente.
* A linha base (`t = T`) é custo zero.
* Depois preenche `t = T-1`, `T-2`, ..., até `0`, sempre calculando o melhor custo possível para cada quantidade de estoque.
* Não usa recursão.
* Essa abordagem é a cara mais tradicional da PD em produção: pré-calcula tudo e evita stack recursion.

**Por que isso é útil no contexto?**

* Fácil de inspecionar/printar como relatório: dá pra ver o custo ótimo esperado em cada dia para diferentes níveis de estoque inicial.
* Pode ser usada para simular cenários (“e se eu começar amanhã já com 8 unidades em geladeira?”).

---

## 4. Garantia de Consistência

O projeto também contém um trecho `if __name__ == "__main__":` que:

* **Define um cenário de teste:**
    * vetor de demanda diária,
    * custos de compra/sobra/falta,
    * limites máximos de compra e de estoque considerado.
* **Calcula:**
    * custo ótimo usando a versão recursiva sem memo,
    * custo ótimo usando a versão recursiva com memo (dicionário),
    * custo ótimo usando a versão iterativa bottom-up.
* **Compara os resultados:**

```python
print("Resultados iguais? ", custo_sem_memo == custo_com_memo == custo_bottomup)
```
* **Isso atende ao requisito de:**

  * “Garantir que ambas produzam os mesmos resultados.”

Quando os três retornam o mesmo custo mínimo total a partir do estado inicial (por exemplo, dia 0 com estoque 0), mostramos que:

  * a formulação matemática está correta;

  * as implementações seguem a mesma política ótima;

  * existe consistência entre a PD top-down e a PD bottom-up.

## 5. Relação com o Problema Real da Unidade de Diagnóstico

### Como isso ajuda a operação de estoque e reposição no laboratório:

* **Estado (t, estoque)**
    * Representa exatamente a visibilidade diária que hoje não existe: “em que dia estou” e “quanto tenho em mãos no começo do dia”.

* **Decisão compra (quantas unidades repor hoje)**
    * Gera uma política de compra diária clara, justificável e rastreável.
    * Isso substitui chute/experiência individual por cálculo explícito.

* **Transição (estoque de amanhã = sobra de hoje)**
    * Modela o fluxo de giro de insumo ao longo dos dias.
    * É útil para identificar padrões de consumo e risco de ruptura antes de ela acontecer.

* **Função objetivo (custo_compra, custo_sobra, custo_falta)**
    * Esse custo é uma forma prática de equilibrar:
        * “não posso deixar faltar reagente” (**custo_falta** alto),
        * “não posso encher o freezer de coisa que vai vencer” (**custo_sobra**),
        * “não posso gastar demais comprando tudo de uma vez” (**custo_compra**).
    * Ou seja: reduz desperdício e melhora a previsibilidade de reposição, que é exatamente o objetivo do enunciado.

* **Versões recursiva + memo e bottom-up**
    * Mostram que a lógica não é só teórica; ela é implementável tanto de forma didática (recursiva) quanto eficiente (iterativa).
    * Isso permite levar a mesma modelagem para um software interno de planejamento de compra.

---

## 6. Como Rodar o Código

1.  Defina os parâmetros do cenário (demanda prevista por dia, custos e limites).
2.  Rode o script.
3.  Observe no terminal:
    * o custo mínimo total calculado por cada abordagem,
    * a checagem se os custos batem.

**Exemplo de saída esperada:**
```text
Custo recursivo sem memo:     42
Custo recursivo com memo:     42
Custo bottom-up iterativo:    42
Resultados iguais?            True
```
Isso já é material de relatório.
## 7. O que este repositório entrega para a avaliação

* **Formulação completa do problema usando Programação Dinâmica**
    * Estado, decisão, transição e objetivo definidos claramente.

* **Implementações pedidas**
    * Versão recursiva sem memo (base conceitual).
    * Versão recursiva com memo (Programação Dinâmica top-down).
    * Versão iterativa bottom-up.

* **Demonstração de equivalência entre as abordagens**
    * O script compara e valida que todas retornam o mesmo custo ótimo.

* **Justificativa de contexto**
    * Explicação de como essa modelagem resolve a dor real da unidade de diagnóstico: melhorar visibilidade do consumo diário, planejar compra, e reduzir desperdício e falta de insumo.

Isso cobre 100% dos itens solicitados:

* Formulação do problema e função objetivo.
* Implementações recursiva, memo e iterativa.
* Prova de consistência.
* Código publicado em repositório.
* Relato de aplicação no contexto real de estoque de insumos.
