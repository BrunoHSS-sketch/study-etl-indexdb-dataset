import polars as pl
from loguru import logger

class AppTransformer:
    def __init__(self, raw_data: dict[str, pl.DataFrame]):
        self.raw_data = raw_data

    def transform_df_accounting(self, a: pl.DataFrame) -> pl.LazyFrame:
        df_accounting = (
            a.lazy()
            .with_columns(
               pl.col("ano_competencia").fill_null("ano_caixa"),
                pl.col("mes_competencia").fill_null("mes_caixa"),
                pl.col("equipe").fill_null("No team"),
            )
            .unique(subset=["ano_competencia", "ano_caixa", "mes_caixa", "categoria", "equipe", "valor"])
            .filter(
                pl.col("valor").is_not_null()
            )
        )

        return df_accounting

    def transform_df_teams(self, t: pl.DataFrame) -> pl.LazyFrame:
        df_teams = (
            t.lazy()
            .with_columns(
                pl.int_range(0, t.height).alias("idx"),
            )

            .with_columns(
                pl.when(pl.col("id_pessoa").is_null())
                .then(pl.col("idx") + 1000)
                .otherwise(pl.col("id_pessoa"))
                .alias("id_pessoa"),

                pl.when((pl.col("cargo") == "Associada") | (pl.col("cargo") =="Associado"))
                .then(pl.lit("Associados"))

                .when((pl.col("cargo") == "Co-fundador") | (pl.col("cargo") == "Co-fundadora"))
                .then(pl.lit("Co-fundadores"))

                .when(pl.col("cargo") == "Membra do Conselho Fiscal")
                .then(pl.lit("Conselheiro"))

                .when(pl.col("cargo").is_null())
                .then(pl.lit("Não informado"))

                .otherwise(pl.col("nivel"))
                .alias("nivel"),

                pl.when(pl.col("cargo").is_null())
                .then(pl.lit("Não informado"))
                .otherwise(pl.col("cargo"))
                .alias("cargo"),

                pl.when(pl.col("cargo") == "Diretor Financeiro")
                .then(pl.lit("Financeiro"))
                .when(pl.col("cargo") == "Presidente")
                .then(pl.lit("Presidente"))
                .otherwise(pl.col("equipe"))
                .alias("equipe"),

            ).drop("idx")

            .with_columns(
                pl.col("id_pessoa").cast(pl.String),
                pl.col("data_inicio").cast(pl.Date),
                pl.col("data_fim").cast(pl.Date),
            )
        )
        return df_teams

    def transform_df_people(self, p: pl.DataFrame) -> pl.LazyFrame:
        df_people = (
            p.lazy()
            .with_columns(
                pl.int_range(0, p.height).alias("idx"),
            )

            .with_columns(
                pl.when(pl.col("id").is_null())
                .then(pl.col("idx") + 1000)
                .otherwise(pl.col("id"))
                .alias("id"),

                pl.when(pl.col("descricao").is_null())
                .then(pl.lit("Descricao"))
                .otherwise(pl.col("descricao"))
                .alias("descricao"),

                pl.when((pl.col("email").is_null()) |( pl.col("email") == "-"))
                .then(pl.lit("@email.com"))
                .otherwise(pl.col("email"))
                .alias("email"),

                pl.col("twitter")
                .cast(pl.Utf8)
                .str.extract(r"@([a-zA-Z0-9_]+)", 1)
                .fill_null(
                    pl.col("twitter")
                    .cast(pl.Utf8)
                    .str.extract(r"/([a-zA-Z0-9_]+)$", 1)
                    .fill_null(pl.col("twitter").cast(pl.Utf8))
                )
                .fill_null("")
                .map_elements(lambda x: f"https://x.com/{x}" if x else "https://x.com/",return_dtype=pl.Utf8)
                .alias("twitter"),

                pl.col("github")
                .cast(pl.Utf8)
                .str.extract(r"@([a-zA-Z0-9_]+)", 1)
                .fill_null(
                    pl.col("github")
                    .cast(pl.Utf8)
                    .str.extract(r"/([a-zA-Z0-9_]+)$", 1)
                    .fill_null(pl.col("github").cast(pl.Utf8))
                )
                .fill_null("")
                .map_elements(lambda g: f"https://github.com/{g}" if g else "https://github.com/", return_dtype=pl.Utf8)
                .alias("github"),

                pl.col("website")
                .cast(pl.Utf8)
                .str.extract(r"@([a-zA-Z0-9_]+)", 1)
                .fill_null(
                    pl.col("website")
                    .cast(pl.Utf8)
                    .str.extract(r"/([a-zA-Z0-9_]+)$", 1)
                    .fill_null(pl.col("website").cast(pl.Utf8))
                )
                .fill_null("")
                .map_elements(lambda w: f"https://www.{w}" if w else "https://www.", return_dtype=pl.Utf8)
                .alias("website"),

                pl.col("linkedin")
                .cast(pl.Utf8)
                .str.extract(r"@([a-zA-Z0-9_]+)", 1)
                .fill_null(
                    pl.col("linkedin")
                    .cast(pl.Utf8)
                    .str.extract(r"/([a-zA-Z0-9_]+)$", 1)
                    .fill_null(pl.col("linkedin").cast(pl.Utf8))
                )
                .fill_null("")
                .map_elements(lambda l: f"https://www.linkedin.com/in/{l}" if l else "https://www.linkedin.com/", return_dtype=pl.Utf8)
                .alias("linkedin"),

                pl.col("url_foto")
                .cast(pl.Utf8)
                .str.extract(r"@([a-zA-Z0-9_]+)", 1)
                .fill_null(
                    pl.col("url_foto")
                    .cast(pl.Utf8)
                    .str.extract(r"/([a-zA-Z0-9_]+)$", 1)
                    .fill_null(pl.col("url_foto").cast(pl.Utf8))
                )
                .fill_null("")
                .map_elements(lambda f: f"https://www.{f}" if f else "https://www.flaticon.com/br/icone-gratis/cara_7789836?term=perfil&page=1&position=23&origin=tag&related_id=7789836.", return_dtype=pl.Utf8)
                .alias("url_foto"),

            ).drop("idx")

            .with_columns(
                pl.col("id").cast(pl.String),
            )
        )
        return df_people

    def transform_all(self) -> dict[str, pl.LazyFrame]:
        logger.info("🚧 Iniciando transformação completa dos dados...")

        transformed = {}

        if "contabilidade" in self.raw_data:
            transformed["contabilidade"] = self.transform_df_accounting(self.raw_data["contabilidade"])
            logger.success("✅ Contabilidade transformada com sucesso.")

        if "equipes" in self.raw_data:
            transformed["equipes"] = self.transform_df_teams(self.raw_data["equipes"])
            logger.success("✅ Equipes transformadas com sucesso.")

        if "pessoas" in self.raw_data:
            transformed["pessoas"] = self.transform_df_people(self.raw_data["pessoas"])
            logger.success("✅ Pessoas transformadas com sucesso.")

        return transformed
