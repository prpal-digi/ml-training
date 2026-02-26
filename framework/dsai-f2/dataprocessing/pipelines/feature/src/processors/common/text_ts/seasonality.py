import numpy as np
from pyspark.sql.functions import col, sin, cos, lit

class SeasonalityTransformer:
    def __init__(self, input_col, period=12):
        self.input_col = input_col
        self.period = period

    def transform(self, df):
        # 2 * PI * value / period
        coeff = 2 * np.pi / self.period
        return df.withColumn(f"{self.input_col}_sin", sin(col(self.input_col) * lit(coeff))) \
                 .withColumn(f"{self.input_col}_cos", cos(col(self.input_col) * lit(coeff)))