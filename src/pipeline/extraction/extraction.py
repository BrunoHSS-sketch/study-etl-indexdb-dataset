import polars as pl
from pathlib import Path
from helper.logger import logger
from src.pipeline.transform.transformer import AppTransformer

def extraction(folder_path: str) -> dict[str, pl.LazyFrame]:
    folder = Path(folder_path)
    logger.info(f"📁 Processando arquivos em: {folder}")

    csv_files = list(folder.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError("❌ Nenhum arquivo CSV encontrado.")

    logger.info(f"✅ Encontrados {len(csv_files)} arquivos CSV")

    dataframes = {}

    for file in csv_files:
        file_name = file.name
        logger.info(f"📄 Lendo arquivo: {file_name}")

        if file_name == "br_bd_indicadores_contabilidade.csv":
            dataframes["contabilidade"] = pl.read_csv(file)

        elif file_name == "br_bd_indicadores_equipes.csv":
            dataframes["equipes"] = pl.read_csv(file)

        elif file_name == "br_bd_indicadores_pessoas.csv":
            dataframes["pessoas"] = pl.read_csv(file)

        else:
            logger.info(f"⚠️ Arquivo ignorado: {file_name}")

    if not dataframes:
        raise ValueError("❌ Nenhum dataset reconhecido para transformação.")

    transformer = AppTransformer(dataframes)
    transformed = transformer.transform_all()

    return transformed
