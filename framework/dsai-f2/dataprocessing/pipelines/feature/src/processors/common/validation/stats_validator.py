from pyspark.sql import functions as F

class StatsValidator:
    def __init__(self, max_null_pct=5.0):
        self.max_null_pct = max_null_pct

    def transform(self, df):
        total_rows = df.count()
        if total_rows == 0:
            raise Exception("Input DataFrame is empty.")

        for col_name in df.columns:
            null_count = df.filter(F.col(col_name).isNull() | F.isnan(F.col(col_name))).count()
            null_pct = (null_count / total_rows) * 100

            if null_pct > self.max_null_pct:
                raise ValueError(f"Data Quality Gate Failed: Column '{col_name}' has {null_pct}% nulls.")
        
        return df