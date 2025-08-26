def etl_app():
    import os
    from dotenv import load_dotenv
    from helper.logger import logger
    from src.pipeline.extraction.extraction import extraction
    from src.pipeline.view.viewer import load_data

    load_dotenv()
    folder = os.getenv("PATH_FILES")
    if not folder:
        raise ValueError("Variável de ambiente PATH_FILES não definida.")

    logger.info("🚀 Iniciando pipeline ETL")

    transformed_data = extraction(folder)

    load_data(transformed_data)
