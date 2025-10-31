import math

# ---- versão recursiva----
def dp_topdown_sem_memo(demanda, custo_compra, custo_sobra, custo_falta,
                        MAX_COMPRA, MAX_ESTOQUE):
    T = len(demanda)

    def f(t, estoque):
        if t == T:
            return 0

        melhor_custo = math.inf

        for compra in range(MAX_COMPRA + 1):
            estoque_disponivel = estoque + compra
            consumo_hoje = demanda[t]

            if estoque_disponivel >= consumo_hoje:
                sobra = estoque_disponivel - consumo_hoje
                falta = 0
            else:
                sobra = 0
                falta = consumo_hoje - estoque_disponivel

            custo_dia = (
                custo_compra * compra +
                custo_sobra  * sobra +
                custo_falta  * falta
            )

            estoque_amanha = sobra
            if estoque_amanha > MAX_ESTOQUE:
                estoque_amanha = MAX_ESTOQUE

            custo_total = custo_dia + f(t + 1, estoque_amanha)

            if custo_total < melhor_custo:
                melhor_custo = custo_total

        return melhor_custo

    return f

# ---- versão com memoização(caching) Top-Down ----
def dp_topdown_com_memo(demanda, custo_compra, custo_sobra, custo_falta,
                        MAX_COMPRA, MAX_ESTOQUE):
    T = len(demanda)
    memo = {}

    def f(t, estoque):
        if t == T:
            return 0

        chave = (t, estoque)
        if chave in memo:
            return memo[chave]

        melhor_custo = math.inf

        for compra in range(MAX_COMPRA + 1):
            estoque_disponivel = estoque + compra
            consumo_hoje = demanda[t]

            if estoque_disponivel >= consumo_hoje:
                sobra = estoque_disponivel - consumo_hoje
                falta = 0
            else:
                sobra = 0
                falta = consumo_hoje - estoque_disponivel

            custo_dia = (
                custo_compra * compra +
                custo_sobra  * sobra +
                custo_falta  * falta
            )

            estoque_amanha = sobra
            if estoque_amanha > MAX_ESTOQUE:
                estoque_amanha = MAX_ESTOQUE

            custo_total = custo_dia + f(t + 1, estoque_amanha)

            if custo_total < melhor_custo:
                melhor_custo = custo_total

        memo[chave] = melhor_custo
        return melhor_custo

    return f

# ---- versão iterativa Bottom-up ----
def dp_bottomup(demanda, custo_compra, custo_sobra, custo_falta,
                MAX_COMPRA, MAX_ESTOQUE):
    T = len(demanda)
    dp = [
        [0]*(MAX_ESTOQUE+1)
        for _ in range(T+1)
    ]

    for t in range(T-1, -1, -1):
        for estoque in range(MAX_ESTOQUE+1):
            melhor_custo = math.inf

            for compra in range(MAX_COMPRA + 1):
                estoque_disponivel = estoque + compra
                consumo_hoje = demanda[t]

                if estoque_disponivel >= consumo_hoje:
                    sobra = estoque_disponivel - consumo_hoje
                    falta = 0
                else:
                    sobra = 0
                    falta = consumo_hoje - estoque_disponivel

                custo_dia = (
                    custo_compra * compra +
                    custo_sobra  * sobra +
                    custo_falta  * falta
                )

                estoque_amanha = sobra
                if estoque_amanha > MAX_ESTOQUE:
                    estoque_amanha = MAX_ESTOQUE

                custo_total = custo_dia + dp[t+1][estoque_amanha]

                if custo_total < melhor_custo:
                    melhor_custo = custo_total

            dp[t][estoque] = melhor_custo

    return dp


if __name__ == "__main__":
    # parâmetros de teste
    demanda = [5, 4, 6, 3]
    custo_compra = 2
    custo_sobra  = 1
    custo_falta  = 5
    MAX_COMPRA   = 10
    MAX_ESTOQUE  = 20

    # versão recursiva
    f_sem = dp_topdown_sem_memo(
        demanda, custo_compra, custo_sobra, custo_falta,
        MAX_COMPRA, MAX_ESTOQUE
    )
    custo_sem_memo = f_sem(0, 0)

    # versão memoização (top-down)
    f_com = dp_topdown_com_memo(
        demanda, custo_compra, custo_sobra, custo_falta,
        MAX_COMPRA, MAX_ESTOQUE
    )
    custo_com_memo = f_com(0, 0)

    # versão iterativa (bottom-up)
    dp_tab = dp_bottomup(
        demanda, custo_compra, custo_sobra, custo_falta,
        MAX_COMPRA, MAX_ESTOQUE
    )
    custo_bottomup = dp_tab[0][0]

    print("Custo recursivo sem memo:    ", custo_sem_memo)
    print("Custo recursivo com memo:    ", custo_com_memo)
    print("Custo bottom-up iterativo:   ", custo_bottomup)
    print("Todos iguais?               ",
          (custo_sem_memo == custo_com_memo == custo_bottomup))
