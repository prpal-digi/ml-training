from pyspark.sql.window import Window
from pyspark.sql.functions import lag

class TimeSeriesLagger:
    def __init__(self, partition_col, order_col, target_col, lags=[1, 7]):
        self.lags = lags
        self.partition_col = partition_col
        self.order_col = order_col
        self.target_col = target_col

    def transform(self, df):
        window_spec = Window.partitionBy(self.partition_col).orderBy(self.order_col)
        for l in self.lags:
            df = df.withColumn(f"{self.target_col}_lag_{l}", lag(col(self.target_col), l).over(window_spec))
        return df