import pandas as pd


def analise_nulos(
    df: pd.DataFrame,
    col_data: str = "DATA_REL",
    colunas: list[str] | None = None,
) -> pd.DataFrame:
    """
    Retorna um DataFrame com:
      - índice: nome da coluna analisada (colx)
      - colunas: MultiIndex (data, métrica), com métricas
        {"nr_registros", "nr_registros_nulos", "%NULOS"}
    """
    colunas = colunas or [c for c in df.columns if c != col_data]
    grupos = df.groupby(col_data)[colunas]

    nr_registros = grupos.size()                       # registros por data
    nr_nulos = grupos.apply(lambda g: g.isna().sum())  # nulos por data x coluna

    # nr_registros é igual para todas as colunas dentro de uma data
    total = pd.DataFrame(
        {c: nr_registros for c in colunas}
    )

    resultado = pd.concat(
        {
            "nr_registros": total,
            "nr_registros_nulos": nr_nulos,
            "%NULOS": (nr_nulos / total * 100).round(2),
        },
        axis=1,
    )  # colunas: (métrica, coluna) com índice = data

    # Pivota para: índice = coluna; colunas = (data, métrica)
    resultado = (
        resultado.stack(future_stack=True)      # índice: (data, coluna)
        .rename_axis(index=[col_data, "COLUNA"])
        .unstack(col_data)                      # colunas: (métrica, data)
        .swaplevel(axis=1)                      # colunas: (data, métrica)
    )

    ordem = ["nr_registros", "nr_registros_nulos", "%NULOS"]
    datas = resultado.columns.get_level_values(0).unique()
    resultado = resultado.reindex(
        columns=pd.MultiIndex.from_product([datas, ordem], names=[col_data, "METRICA"])
    )
    return resultado


if __name__ == "__main__":
    df = pd.DataFrame(
        {
            "DATA_REL": ["2026-01-01"] * 3 + ["2026-02-01"] * 2,
            "A": [1, None, 3, 4, None],
            "B": ["x", "y", None, None, None],
        }
    )
    print(analise_nulos(df))
