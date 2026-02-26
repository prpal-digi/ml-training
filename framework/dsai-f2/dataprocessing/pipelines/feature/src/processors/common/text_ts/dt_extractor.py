from pyspark.sql.functions import year, month, dayofmonth, dayofweek, hour

class DateExtractor:
    def __init__(self, input_col, prefix=""):
        self.input_col = input_col
        self.prefix = prefix

    def transform(self, df):
        c = self.input_col
        p = self.prefix
        return df.withColumn(f"{p}year", year(col(c))) \
                 .withColumn(f"{p}month", month(col(c))) \
                 .withColumn(f"{p}day", dayofmonth(col(c))) \
                 .withColumn(f"{p}day_of_week", dayofweek(col(c))) \
                 .withColumn(f"{p}is_weekend", (dayofweek(col(c)).isin([1, 7])).cast("int"))