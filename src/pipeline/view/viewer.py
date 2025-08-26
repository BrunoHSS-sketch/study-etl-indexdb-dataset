import polars as pl
from pathlib import Path
from helper.logger import logger

def load_data(data: dict[str, pl.LazyFrame], output_dir: str = "data/processed", format: str = "parquet"):
    logger.info(f"💾 Iniciando etapa de carregamento. Destino: {output_dir}")

    Path(output_dir).mkdir(parents=True, exist_ok=True)

    for name, lazy_frame in data.items():
        logger.info(f"🔄 Coletando dados transformados: {name}")
        df = lazy_frame.collect()

        output_path = Path(output_dir) / f"{name}.{format}"

        if format == "parquet":
            df.write_parquet(output_path)
        elif format == "csv":
            df.write_csv(output_path)
        elif format == "xlsx":
            df.write_excel(output_path)
        else:
            raise ValueError(f"Formato de saída não suportado: {format}")

        logger.success(f"✅ {name} salvo com sucesso em {output_path}")
