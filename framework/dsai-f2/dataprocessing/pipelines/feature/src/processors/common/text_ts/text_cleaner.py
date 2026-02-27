from pyspark.sql.functions import col, lower, regexp_replace, trim

class TextCleaner:
    def __init__(self, input_col, output_col):
        self.input_col = input_col
        self.output_col = output_col

    def transform(self, df):
        # 1. Lowercase
        # 2. Remove special characters/numbers
        # 3. Trim extra spaces
        return df.withColumn(
            self.output_col,
            trim(regexp_replace(lower(col(self.input_col)), r'[^a-z\s]', ""))
        )